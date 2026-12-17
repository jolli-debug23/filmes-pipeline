"""
painel.py: grava painel/visoes.js com os números do painel.

Uso:
    uv run python src/painel.py

Todo número vem de catalogo.consulta(); este arquivo não tem fórmula própria.
O relatório (analises/relatorio.qmd) lê o mesmo visoes.js e confere os cards da
Visão geral contra o catálogo, por isso o texto de cada valor usa o mesmo
formato dele.

Abas:
    visao_geral  5 métricas do ano, cada uma comparada ao ano anterior
    evolucao     taxa de indicação, volume e Metascore por ano
    origem       taxa de indicação por origem da coleta
    critica      taxa de indicação por faixa de Metascore e de nota IMDb
    genero       taxa de indicação por gênero e Drama x Comédia por origem
    orcamento    taxa de indicação por quartil de orçamento e franquia
Só entram anos da exploração (até ANO); a parte guardada (2023+) fica fora.
"""

from __future__ import annotations

import json
import math
import os
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
os.chdir(ROOT)
import catalogo  # noqa: E402

ANO, ANTERIOR, PRIMEIRO_ANO = 2022, 2021, 2000
SAIDA = ROOT / "painel" / "visoes.js"


def br(x, d=1):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def brs(x, d=1):
    return ("+" if x >= 0 else "-") + br(abs(x), d)


# (id no catálogo, título do card, formato do valor, unidade da variação)
CARDS = [
    ("taxa_oscar_indicacao", f"Taxa de indicação ao Oscar ({ANO})",
     lambda v: f"{v * 100:.1f}".replace(".", ",") + "%", "p.p."),
    ("n_oscar_indicacao", f"Filmes indicados ao Oscar ({ANO})",
     lambda v: f"{int(round(v)):,}".replace(",", "."), "%"),
    ("num_filmes", f"Filmes analisados no ano ({ANO})",
     lambda v: f"{int(round(v)):,}".replace(",", "."), "%"),
    ("orcamento_mediano", f"Orçamento mediano ({ANO})",
     lambda v: f"US$ {v / 1e6:.1f}".replace(".", ",") + " mi", "%"),
    ("metascore_medio", f"Metascore médio da crítica ({ANO})",
     lambda v: f"{v:.1f}".replace(".", ","), "%"),
]


def num(x):
    x = float(x)
    return None if math.isnan(x) else round(x, 6)


def valores_ano(ano: int) -> dict[str, float]:
    linha = catalogo.consulta(
        metricas=[c[0] for c in CARDS], agrupamento=["ano"], recorte=f"ano = {ano}"
    ).iloc[0]
    return {c[0]: float(linha[c[0]]) for c in CARDS}


def visao_geral() -> dict:
    atual, antes = valores_ano(ANO), valores_ano(ANTERIOR)
    cards = []
    for cid, titulo, fmt, unidade in CARDS:
        if unidade == "p.p.":
            delta = (atual[cid] - antes[cid]) * 100
        else:
            delta = (atual[cid] / antes[cid] - 1) * 100
        cards.append(
            {
                "id": cid,
                "titulo": titulo,
                "valor": fmt(atual[cid]),
                "anterior": fmt(antes[cid]),
                "variacao": f"{brs(delta)} {unidade}" if unidade == "p.p." else f"{brs(delta)}%",
                "sobe": delta >= 0,
            }
        )
    taxa = cards[0]
    return {
        "titulo": (
            f"Em {ANO}, {taxa['valor']} dos filmes analisados foram indicados ao Oscar, "
            f"{taxa['variacao']} sobre {ANTERIOR}"
        ),
        "ano": ANO,
        "ano_anterior": ANTERIOR,
        "cards": cards,
    }


def evolucao() -> dict:
    df = catalogo.consulta(
        metricas=["taxa_oscar_indicacao", "n_oscar_indicacao", "num_filmes", "metascore_medio"],
        agrupamento=["ano"],
    )
    df["ano"] = df["ano"].astype(int)
    df = df[(df["ano"] >= PRIMEIRO_ANO) & (df["ano"] <= ANO)].sort_values("ano")
    anos = df["ano"].tolist()
    taxa = [num(v) for v in df["taxa_oscar_indicacao"]]
    validos = [(t, a) for t, a in zip(taxa, anos) if t is not None]
    pico_t, pico_a = max(validos)
    piso_t, piso_a = min(validos)
    return {
        "titulo": (
            f"A taxa anual de indicação oscilou entre {br(piso_t * 100)}% ({piso_a}) "
            f"e {br(pico_t * 100)}% ({pico_a})"
        ),
        "anos": anos,
        "taxa": taxa,
        "indicados": [num(v) for v in df["n_oscar_indicacao"]],
        "filmes": [num(v) for v in df["num_filmes"]],
        "metascore": [num(v) for v in df["metascore_medio"]],
    }


def origem() -> dict:
    df = catalogo.consulta(
        metricas=["n_base_oscar", "n_oscar_indicacao", "taxa_oscar_indicacao"],
        agrupamento=["origem_coleta"],
    ).set_index("origem_coleta")
    linhas = [
        {
            "origem": nome,
            "filmes": int(round(r["n_base_oscar"])),
            "indicados": int(round(r["n_oscar_indicacao"])),
            "taxa": num(r["taxa_oscar_indicacao"]),
        }
        for nome, r in df.iterrows()
    ]
    taxas = {l["origem"]: l["taxa"] for l in linhas}
    razao = taxas["legado_popularidade"] / taxas["universo_por_mes"]
    return {
        "titulo": (
            f"Filmes coletados por popularidade foram indicados {br(razao)} vezes mais "
            f"que os da amostra mensal"
        ),
        "linhas": linhas,
    }

N_MIN_GENERO = 20  # gêneros com menos pares filme-gênero ficam fora do gráfico
N_MIN_CELULA = 10  # células com menos filmes ficam marcadas como "poucos"


def pp(x, d=1):
    return f"{brs(x * 100, d)} p.p."


def critica() -> dict:
    blocos = {}
    for chave, dim in (("metascore", "faixa_metascore"), ("imdb", "faixa_imdb")):
        df = catalogo.consulta(
            ["taxa_oscar_indicacao", "n_base_oscar"], [dim], recorte=f"{dim} IS NOT NULL"
        )
        blocos[chave] = [
            {"faixa": str(r[dim]).split(". ", 1)[1], "taxa": num(r["taxa_oscar_indicacao"]),
             "n": int(r["n_base_oscar"])}
            for _, r in df.iterrows()
        ]
    m = blocos["metascore"]
    return {
        "titulo": (
            f"Na exploração, filmes com Metascore 80 ou mais foram indicados em "
            f"{br(m[-1]['taxa'] * 100)}%, contra {br(m[0]['taxa'] * 100)}% abaixo de 40 "
            f"({pp(m[-1]['taxa'] - m[0]['taxa'])})"
        ),
        **blocos,
    }


def genero() -> dict:
    df = catalogo.consulta(
        ["taxa_oscar_indicacao_genero", "n_base_oscar_genero"], ["genero_nome"]
    )
    df = df[df["n_base_oscar_genero"] >= N_MIN_GENERO].sort_values(
        "taxa_oscar_indicacao_genero", ascending=False
    )
    linhas = [
        {"genero": r["genero_nome"], "taxa": num(r["taxa_oscar_indicacao_genero"]),
         "n": int(r["n_base_oscar_genero"])}
        for _, r in df.iterrows()
    ]
    t = {l["genero"]: l["taxa"] for l in linhas}
    par = catalogo.consulta(
        ["taxa_oscar_indicacao_genero", "n_base_oscar_genero"],
        ["genero_nome", "origem_coleta"],
        recorte="genero_nome IN ('Drama', 'Comédia')",
    )
    por_origem = []
    for o in sorted(par["origem_coleta"].unique()):
        s = par[par["origem_coleta"] == o].set_index("genero_nome")
        dr, co = s.loc["Drama"], s.loc["Comédia"]
        por_origem.append({
            "origem": o,
            "drama": num(dr["taxa_oscar_indicacao_genero"]), "n_drama": int(dr["n_base_oscar_genero"]),
            "comedia": num(co["taxa_oscar_indicacao_genero"]), "n_comedia": int(co["n_base_oscar_genero"]),
            "dif": num(dr["taxa_oscar_indicacao_genero"] - co["taxa_oscar_indicacao_genero"]),
        })
    return {
        "titulo": (
            f"Drama ({br(t['Drama'] * 100)}%) tem cerca do dobro da taxa da Comédia "
            f"({br(t['Comédia'] * 100)}%), mas a diferença em p.p. muda com a coleta"
        ),
        "linhas": linhas,
        "drama_comedia_por_origem": por_origem,
    }


def orcamento() -> dict:
    df = catalogo.consulta(
        ["taxa_oscar_indicacao", "n_base_oscar"], ["faixa_orcamento", "tem_franquia"],
        recorte="faixa_orcamento IS NOT NULL",
    )
    geral = catalogo.consulta(
        ["taxa_oscar_indicacao", "n_base_oscar"], ["faixa_orcamento"],
        recorte="faixa_orcamento IS NOT NULL",
    ).set_index("faixa_orcamento")
    faixas = sorted(geral.index)
    porfaixa = [
        {
            "faixa": f, "taxa": num(geral.loc[f, "taxa_oscar_indicacao"]),
            "n": int(geral.loc[f, "n_base_oscar"]),
            "franquia": {
                ("sim" if fr else "nao"): {
                    "taxa": num(r["taxa_oscar_indicacao"]), "n": int(r["n_base_oscar"]),
                    "poucos": bool(r["n_base_oscar"] < N_MIN_CELULA),
                }
                for fr, r in ((r["tem_franquia"], r) for _, r in df[df["faixa_orcamento"] == f].iterrows())
            },
        }
        for f in faixas
    ]
    dif = geral.loc[faixas[-1], "taxa_oscar_indicacao"] - geral.loc[faixas[0], "taxa_oscar_indicacao"]
    return {
        "titulo": (
            f"Na exploração, o maior quartil de orçamento tem {pp(dif)} sobre o menor, "
            f"mas parte disso vem da coleta e a parte guardada não decidiu"
        ),
        "faixas": porfaixa,
    }


def main() -> None:
    dados = {
        "gerado_em": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "visao_geral": visao_geral(),
        "evolucao": evolucao(),
        "origem": origem(),
        "critica": critica(),
        "genero": genero(),
        "orcamento": orcamento(),
    }
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(
        "window.DADOS_PAINEL = " + json.dumps(dados, ensure_ascii=False, indent=1) + ";\n",
        encoding="utf-8",
    )
    print(f"Gravado {SAIDA} ({len(dados['visao_geral']['cards'])} cards na Visão geral e 6 abas).")


if __name__ == "__main__":
    main()
