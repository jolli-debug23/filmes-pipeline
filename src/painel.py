"""Gera painel/visoes.js a partir do catálogo de métricas.

Uso:
    uv run python src/painel.py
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

SAIDA = ROOT / "painel" / "visoes.js"

INDICADORES_NUCLEO = [
    ("roi_mediano", "ROI bruto mediano"),
    ("roi_iqr", "Dispersão do ROI bruto (IQR)"),
    ("n_roi_validos", "Filmes com ROI bruto calculável"),
    ("retorno_bruto_por_orcamento", "Retorno bruto ponderado"),
    ("orcamento_mediano", "Orçamento mediano"),
]

# Mantém o formato consumido pelo relatório existente; todos os valores são
# consultados no catálogo e a comparação cobre dois anos da exploração.
CARDS_RELATORIO = [
    ("taxa_oscar_indicacao", f"Taxa de indicação ao Oscar (2022)", "percentual"),
    ("n_oscar_indicacao", "Filmes indicados ao Oscar (2022)", "inteiro"),
    ("num_filmes", "Filmes analisados no ano (2022)", "inteiro"),
    ("orcamento_mediano", "Orçamento mediano (2022)", "orcamento"),
    ("metascore_medio", "Metascore médio da crítica (2022)", "decimal"),
]


def _json_value(value):
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if hasattr(value, "item"):
        value = value.item()
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    return value


def _registros(dataframe):
    return [
        {chave: _json_value(valor) for chave, valor in linha.items()}
        for linha in dataframe.to_dict(orient="records")
    ]


def _valor_metrica(nome):
    return _json_value(catalogo.consulta(nome))


def _formatar_relatorio(valor, formato):
    if formato == "percentual":
        return f"{valor * 100:.1f}".replace(".", ",") + "%"
    if formato == "inteiro":
        return f"{int(round(valor)):,}".replace(",", ".")
    if formato == "orcamento":
        return f"US$ {valor / 1e6:.1f}".replace(".", ",") + " mi"
    return f"{valor:.1f}".replace(".", ",")


def _visao_geral_relatorio():
    metricas = [item[0] for item in CARDS_RELATORIO]

    def valores_ano(ano):
        linha = catalogo.consulta(metricas, ["ano"], f"ano = {ano}")
        if linha.empty:
            raise ValueError(f"Não há métricas da exploração para o ano {ano}.")
        return {nome: float(linha.iloc[0][nome]) for nome in metricas}

    atual, anterior = valores_ano(2022), valores_ano(2021)
    cards = []
    for nome, titulo, formato in CARDS_RELATORIO:
        variacao, unidade = catalogo.variacao_anual(
            nome, atual[nome], anterior[nome]
        )
        prefixo = "+" if variacao >= 0 else "-"
        variacao_texto = f"{prefixo}{abs(variacao):.1f}".replace(".", ",")
        variacao_formatada = (
            f"{variacao_texto} {unidade}"
            if unidade == "p.p."
            else f"{variacao_texto}{unidade}"
        )
        cards.append(
            {
                "id": nome,
                "titulo": titulo,
                "valor": _formatar_relatorio(atual[nome], formato),
                "anterior": _formatar_relatorio(anterior[nome], formato),
                "variacao": variacao_formatada,
                "sobe": variacao >= 0,
            }
        )
    taxa = cards[0]
    return {
        "titulo": (
            f"Em 2022, {taxa['valor']} dos filmes analisados foram indicados ao Oscar, "
            f"{taxa['variacao']} sobre 2021"
        ),
        "ano": 2022,
        "ano_anterior": 2021,
        "cards": cards,
    }


def _definicoes(metricas):
    campos = (
        "rotulo",
        "fato",
        "formula",
        "filtro",
        "unidade",
        "kpi",
        "tipo",
        "ramo_arvore",
        "tratamento_nulos",
        "tratamento_zeros",
        "restricao_soma",
        "objetivo",
        "observacao",
    )
    return {
        nome: {campo: metrica[campo] for campo in campos}
        for nome, metrica in (
            (nome, catalogo.CATALOGO["metricas"][nome]) for nome in metricas
        )
    }


def construir_dados():
    catalogo.conferir(verbose=False)
    ids_metricas = [nome for nome, _ in INDICADORES_NUCLEO] + [
        "roi_mediano_genero",
        "roi_iqr_genero",
        "n_roi_validos",
        "retorno_bruto_por_orcamento",
        "orcamento_mediano",
        "duracao_mediana_genero",
        "duracao_iqr_genero",
        "n_duracao_genero",
        "n_filmes_janela_lancamento",
        "n_base_oscar",
        "taxa_oscar_indicacao_janela",
        "n_critica_publico_validos",
        "correlacao_critica_publico",
        "roi_mediano_guardada_q4",
        "roi_iqr_guardada_q4",
    ]
    valores_nucleo = [
        {
            "id": nome,
            "titulo": rotulo,
            "valor": _valor_metrica(nome),
            "definicao": _definicoes([nome])[nome],
        }
        for nome, rotulo in INDICADORES_NUCLEO
    ]

    roi_genero = catalogo.consulta(
        ["roi_mediano_genero", "roi_iqr_genero"], ["genero_nome"]
    ).sort_values("roi_mediano_genero", ascending=False)
    quartis = catalogo.consulta(
        ["n_roi_validos", "roi_mediano", "retorno_bruto_por_orcamento"],
        ["faixa_orcamento"],
        "faixa_orcamento IS NOT NULL AND roi_bruto IS NOT NULL",
    )
    marginal = catalogo.consulta_retorno_marginal("exploracao")
    marginal_guardada = catalogo.consulta_retorno_marginal("guardada")
    q4_guardada = next(
        linha
        for linha in _registros(marginal_guardada)
        if linha["faixa_orcamento"] == "Q4"
    )
    resumo_q4 = catalogo.consulta(
        ["roi_mediano_guardada_q4", "roi_iqr_guardada_q4"]
    ).iloc[0]
    q4_guardada.update(
        {
            "roi_mediano": _json_value(resumo_q4["roi_mediano_guardada_q4"]),
            "roi_iqr": _json_value(resumo_q4["roi_iqr_guardada_q4"]),
        }
    )

    duracao = catalogo.consulta(
        ["duracao_mediana_genero", "duracao_iqr_genero", "n_duracao_genero"],
        ["genero_nome"],
    ).sort_values("duracao_mediana_genero", ascending=False)
    faixas_duracao = catalogo.consulta(
        ["n_duracao_genero"],
        ["genero_nome", "faixa_duracao"],
        "faixa_duracao IS NOT NULL",
    )
    janelas = catalogo.consulta(
        [
            "n_filmes_janela_lancamento",
            "n_base_oscar",
            "taxa_oscar_indicacao_janela",
        ],
        ["janela_lancamento"],
    )
    critica_publico = catalogo.consulta(
        ["n_critica_publico_validos", "correlacao_critica_publico"]
    ).iloc[0]

    definicoes = _definicoes(ids_metricas)
    return {
        "gerado_em": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "snapshot": dict(catalogo.SNAPSHOT_REFERENCIA),
        "visao_geral": _visao_geral_relatorio(),
        "indicadores_nucleo": valores_nucleo,
        "roi_por_genero": _registros(roi_genero),
        "quartis_orcamento": _registros(quartis),
        "retorno_marginal": _registros(marginal),
        "q4_guardada": q4_guardada,
        "duracao_por_genero": _registros(duracao),
        "faixas_duracao": _registros(faixas_duracao),
        "janelas_lancamento": _registros(janelas),
        "critica_publico": {
            "n_validos": _json_value(critica_publico["n_critica_publico_validos"]),
            "correlacao": _json_value(critica_publico["correlacao_critica_publico"]),
        },
        "definicoes": definicoes,
        "definicao_retorno_marginal": dict(
            catalogo.CATALOGO["consultas_especiais"]["retorno_marginal"]
        ),
        "dimensoes": {
            nome: dict(catalogo.CATALOGO["dimensoes"][nome])
            for nome in ("faixa_orcamento", "faixa_duracao", "janela_lancamento")
        },
        "arvore_problemas": dict(catalogo.CATALOGO["arvore_problemas"]),
    }


def main() -> None:
    dados = construir_dados()
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(
        "window.DADOS_PAINEL = "
        + json.dumps(dados, ensure_ascii=False, indent=1, allow_nan=False)
        + ";\n",
        encoding="utf-8",
    )
    print(
        f"Gravado {SAIDA}: 5 indicadores do núcleo, snapshot "
        f"{dados['snapshot']['data']} ({dados['snapshot']['trusted']} trusted)."
    )


if __name__ == "__main__":
    main()
