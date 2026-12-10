"""
painel.py: gera painel/visoes.js a partir de src/catalogo.py para o painel.html.

Uso:
    uv run python src/painel.py

Como abrir o painel no navegador:
    uv run python -m http.server 8000 --directory painel
    (depois acesse http://localhost:8000/painel.html)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalogo  # noqa: E402

ROOT_DIR = Path(__file__).resolve().parent.parent
PAINEL_DIR = ROOT_DIR / "painel"
SAIDA_JS = PAINEL_DIR / "visoes.js"


def _var_pct(atual: float, anterior: float) -> dict:
    if anterior == 0:
        return {"delta": 0.0, "texto": "0,0%", "direcao": "neutro"}
    diff = ((atual - anterior) / anterior) * 100.0
    sinal = "+" if diff > 0 else ""
    direcao = "positivo" if diff > 0 else ("negativo" if diff < 0 else "neutro")
    return {
        "delta": round(diff, 1),
        "texto": f"{sinal}{diff:.1f}%".replace(".", ","),
        "direcao": direcao,
    }


def _var_pp(atual_pct: float, anterior_pct: float) -> dict:
    diff = atual_pct - anterior_pct
    sinal = "+" if diff > 0 else ""
    direcao = "positivo" if diff > 0 else ("negativo" if diff < 0 else "neutro")
    return {
        "delta": round(diff, 1),
        "texto": f"{sinal}{diff:.1f} p.p.".replace(".", ","),
        "direcao": direcao,
    }


def _fmt_int(v: float) -> str:
    return f"{int(round(v)):,}".replace(",", ".")


def _fmt_pct(v: float) -> str:
    return f"{v:.1f}%".replace(".", ",")


def _fmt_nota(v: float) -> str:
    return f"{v:.1f}".replace(".", ",")


def _fmt_moeda_mi(v: float) -> str:
    return f"US$ {v / 1e6:.1f} mi".replace(".", ",")


def construir_visao_geral() -> dict:
    """
    Cinco métricas do catálogo comparadas ao ano anterior (2022 contra 2021,
    os dois últimos anos completos da base de exploração antes do corte de 2023).
    """
    por_ano = catalogo.consulta(
        metricas=[
            "num_filmes",
            "n_base_oscar",
            "n_oscar_indicacao",
            "taxa_oscar_indicacao",
            "orcamento_mediano",
            "nota_imdb_media",
            "metascore_medio",
        ],
        agrupamento=["ano"],
        recorte="ano IN (2021, 2022)",
    ).set_index("ano")

    total_base = catalogo.consulta(
        metricas=["n_base_oscar", "n_oscar_indicacao", "taxa_oscar_indicacao"],
    ).iloc[0]

    a21 = por_ano.loc[2021]
    a22 = por_ano.loc[2022]

    taxa_22 = float(a22["taxa_oscar_indicacao"]) * 100.0
    taxa_21 = float(a21["taxa_oscar_indicacao"]) * 100.0
    taxa_total = float(total_base["taxa_oscar_indicacao"]) * 100.0

    cards = [
        {
            "id": "taxa_oscar_indicacao",
            "kpi": True,
            "titulo": "Taxa de indicação ao Oscar (2022)",
            "valor": _fmt_pct(taxa_22),
            "comparacao": _var_pp(taxa_22, taxa_21),
            "referencia": f"2021: {_fmt_pct(taxa_21)} | Total base (2000–2022): {_fmt_pct(taxa_total)}",
        },
        {
            "id": "n_oscar_indicacao",
            "kpi": False,
            "titulo": "Filmes indicados ao Oscar (2022)",
            "valor": _fmt_int(a22["n_oscar_indicacao"]),
            "comparacao": _var_pct(float(a22["n_oscar_indicacao"]), float(a21["n_oscar_indicacao"])),
            "referencia": f"2021: {_fmt_int(a21['n_oscar_indicacao'])} filmes indicados",
        },
        {
            "id": "num_filmes",
            "kpi": False,
            "titulo": "Filmes analisados no ano (2022)",
            "valor": _fmt_int(a22["num_filmes"]),
            "comparacao": _var_pct(float(a22["num_filmes"]), float(a21["num_filmes"])),
            "referencia": f"2021: {_fmt_int(a21['num_filmes'])} filmes na base",
        },
        {
            "id": "orcamento_mediano",
            "kpi": False,
            "titulo": "Orçamento mediano (2022)",
            "valor": _fmt_moeda_mi(float(a22["orcamento_mediano"])),
            "comparacao": _var_pct(float(a22["orcamento_mediano"]), float(a21["orcamento_mediano"])),
            "referencia": f"2021: {_fmt_moeda_mi(float(a21['orcamento_mediano']))}",
        },
        {
            "id": "metascore_medio",
            "kpi": False,
            "titulo": "Metascore médio da crítica (2022)",
            "valor": _fmt_nota(float(a22["metascore_medio"])),
            "comparacao": _var_pct(float(a22["metascore_medio"]), float(a21["metascore_medio"])),
            "referencia": f"2021: {_fmt_nota(float(a21['metascore_medio']))} | IMDb 2022: {_fmt_nota(float(a22['nota_imdb_media']))}",
        },
    ]

    serie_anual = catalogo.consulta(
        metricas=["n_base_oscar", "n_oscar_indicacao", "taxa_oscar_indicacao"],
        agrupamento=["ano"],
    )

    return {
        "periodo_atual": 2022,
        "periodo_anterior": 2021,
        "cards": cards,
        "serie_anual": [
            {
                "ano": int(r["ano"]),
                "n_base": int(r["n_base_oscar"]),
                "n_indicados": int(r["n_oscar_indicacao"]),
                "taxa_pct": round(float(r["taxa_oscar_indicacao"]) * 100.0, 1),
            }
            for _, r in serie_anual.iterrows()
        ],
    }


def construir_aba_coleta() -> dict:
    """Aba 1: O critério de coleta explica mais de 9x de diferença na taxa do Oscar."""
    geral = catalogo.consulta(
        metricas=["n_base_oscar", "n_oscar_indicacao", "taxa_oscar_indicacao"],
        agrupamento=["origem_coleta"],
    )
    por_decada = catalogo.consulta(
        metricas=["n_base_oscar", "n_oscar_indicacao", "taxa_oscar_indicacao"],
        agrupamento=["decada", "origem_coleta"],
    )
    return {
        "titulo_aba": "Viés de coleta: populares têm 36,6% de Oscar contra 4,0% no universo mensal",
        "subtitulo": "Sem separar a origem da coleta, qualquer análise superestima a chance de indicação.",
        "geral": [
            {
                "origem": r["origem_coleta"],
                "n": int(r["n_base_oscar"]),
                "indicados": int(r["n_oscar_indicacao"]),
                "taxa_pct": round(float(r["taxa_oscar_indicacao"]) * 100.0, 1),
            }
            for _, r in geral.iterrows()
        ],
        "por_decada": [
            {
                "decada": f"{int(r['decada'])}s",
                "origem": r["origem_coleta"],
                "n": int(r["n_base_oscar"]),
                "taxa_pct": round(float(r["taxa_oscar_indicacao"]) * 100.0, 1),
            }
            for _, r in por_decada.iterrows()
        ],
    }


def construir_aba_notas() -> dict:
    """Aba 2: Nota da crítica (Metascore) e do público (IMDb) concentram as indicações no topo."""
    meta = catalogo.consulta(
        metricas=["n_base_oscar", "n_oscar_indicacao", "taxa_oscar_indicacao"],
        agrupamento=["faixa_metascore"],
        recorte="faixa_metascore IS NOT NULL",
    )
    imdb = catalogo.consulta(
        metricas=["n_base_oscar", "n_oscar_indicacao", "taxa_oscar_indicacao"],
        agrupamento=["faixa_imdb"],
        recorte="faixa_imdb IS NOT NULL",
    )
    return {
        "titulo_aba": "Crítica e público: filmes nota 80+ no Metascore chegam a 68,0% de indicação",
        "subtitulo": "Tanto Metascore (+66,0 p.p.) quanto IMDb (+62,9 p.p.) separam fortemente os extremos.",
        "metascore": [
            {
                "faixa": r["faixa_metascore"],
                "n": int(r["n_base_oscar"]),
                "indicados": int(r["n_oscar_indicacao"]),
                "taxa_pct": round(float(r["taxa_oscar_indicacao"]) * 100.0, 1),
            }
            for _, r in meta.iterrows()
        ],
        "imdb": [
            {
                "faixa": r["faixa_imdb"],
                "n": int(r["n_base_oscar"]),
                "indicados": int(r["n_oscar_indicacao"]),
                "taxa_pct": round(float(r["taxa_oscar_indicacao"]) * 100.0, 1),
            }
            for _, r in imdb.iterrows()
        ],
    }


def construir_aba_genero() -> dict:
    """Aba 3: Drama supera Comédia, mas a vantagem encolhe dentro da coleta mensal."""
    grupos = catalogo.consulta(
        metricas=["taxa_oscar_indicacao_agregada", "nota_imdb_media_agregada"],
        agrupamento=["grupo_genero"],
    ).sort_values("taxa_oscar_indicacao_agregada", ascending=False)

    detalhe_coleta = catalogo.consulta(
        metricas=["n_base_oscar_genero", "taxa_oscar_indicacao_genero"],
        agrupamento=["genero_nome", "origem_coleta"],
        recorte="genero_nome IN ('Drama', 'Comédia', 'História', 'Terror')",
    )
    return {
        "titulo_aba": "Gênero: Drama (27,5%) supera Comédia (13,5%), mas cai para +3,9 p.p. na coleta mensal",
        "subtitulo": "A vantagem histórica do Drama diminui quando removemos o viés dos filmes mais populares.",
        "por_grupo": [
            {
                "grupo": r["grupo_genero"],
                "taxa_pct": round(float(r["taxa_oscar_indicacao_agregada"]) * 100.0, 1),
                "imdb_medio": round(float(r["nota_imdb_media_agregada"]), 2),
            }
            for _, r in grupos.iterrows()
        ],
        "comparacao_coleta": [
            {
                "genero": r["genero_nome"],
                "origem": r["origem_coleta"],
                "n": int(r["n_base_oscar_genero"]),
                "taxa_pct": round(float(r["taxa_oscar_indicacao_genero"]) * 100.0, 1),
            }
            for _, r in detalhe_coleta.iterrows()
        ],
    }


def construir_aba_orcamento() -> dict:
    """Aba 4: Orçamento mais alto eleva indicações, enquanto franquias não superam obras originais."""
    orc_franquia = catalogo.consulta(
        metricas=["n_base_oscar", "n_oscar_indicacao", "taxa_oscar_indicacao"],
        agrupamento=["faixa_orcamento", "tem_franquia"],
        recorte="faixa_orcamento IS NOT NULL",
    )
    return {
        "titulo_aba": "Orçamento e franquia: maior orçamento eleva indicações; franquias não lideram",
        "subtitulo": "Do 1º ao 4º quartil de orçamento a taxa sobe de 7,9% para 45,8%, sem vantagem consistente de franquias.",
        "faixas": [
            {
                "faixa": r["faixa_orcamento"],
                "franquia": "Franquia" if bool(r["tem_franquia"]) else "Fora de franquia",
                "n": int(r["n_base_oscar"]),
                "indicados": int(r["n_oscar_indicacao"]),
                "taxa_pct": round(float(r["taxa_oscar_indicacao"]) * 100.0, 1),
            }
            for _, r in orc_franquia.iterrows()
        ],
    }


def main() -> None:
    PAINEL_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "projeto": "Filmes TMDB + OMDB — Fatores associados à indicação ao Oscar",
        "nota_rodape": "Base: camada gold (parte guardada 2023+ excluída conforme desenho do catálogo).",
        "visao_geral": construir_visao_geral(),
        "abas": {
            "coleta": construir_aba_coleta(),
            "notas": construir_aba_notas(),
            "genero": construir_aba_genero(),
            "orcamento": construir_aba_orcamento(),
        },
    }

    conteudo = "window.DADOS_PAINEL = " + json.dumps(payload, ensure_ascii=False, indent=2) + ";\n"
    SAIDA_JS.write_text(conteudo, encoding="utf-8")
    print(f"Painel atualizado com sucesso em {SAIDA_JS}")
    for c in payload["visao_geral"]["cards"]:
        print(f" - {c['titulo']}: {c['valor']} ({c['comparacao']['texto']})")


if __name__ == "__main__":
    main()