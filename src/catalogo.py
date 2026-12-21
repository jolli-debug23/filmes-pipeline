"""Catálogo de métricas da camada Gold e de indicadores derivados.

Uso:
    uv run python src/catalogo.py

As métricas da exploração leem data/gold/; os dois marcadores de ausência
de orçamento/receita são preservados a partir da trusted. A parte guardada
fica em uma view separada e só é consultada explicitamente.
"""

from __future__ import annotations

import math
from datetime import date, datetime
from pathlib import Path
from typing import Literal

import duckdb
from parametros import DATA_FINAL, DATA_INICIAL

GOLD = Path("data/gold")
TRUSTED = Path("data/trusted/filmes.parquet")
TABELAS_GOLD = [
    "fato_filme",
    "dim_data",
    "dim_genero",
    "dim_origem",
    "dim_perfil",
    "ponte_filme_genero",
    "fato_oscar_genero_decada",
]

_CON: duckdb.DuckDBPyConnection | None = None


def _caminho_sql(path: Path) -> str:
    return "'" + path.as_posix().replace("'", "''") + "'"


def _get_connection() -> duckdb.DuckDBPyConnection:
    """Cria views sobre as tabelas Gold e as flags de ausência da trusted."""
    global _CON
    if _CON is not None:
        return _CON

    caminhos = {nome: GOLD / f"{nome}.parquet" for nome in TABELAS_GOLD}
    ausentes = [str(path) for path in caminhos.values() if not path.is_file()]
    if not TRUSTED.is_file():
        ausentes.append(str(TRUSTED))
    if ausentes:
        raise FileNotFoundError(
            "Camada(s) necessária(s) não encontrada(s). Execute src/transform.py "
            "e src/model.py antes: " + ", ".join(ausentes)
        )

    con = duckdb.connect()
    con.execute(
        f"""
        CREATE VIEW trusted_flags AS
        SELECT tmdb_id, orcamento_desconhecido, receita_desconhecida
        FROM read_parquet({_caminho_sql(TRUSTED)})
        """
    )
    t = {nome: _caminho_sql(path) for nome, path in caminhos.items()}
    con.execute(
        f"""
        CREATE VIEW base_filmes AS
        WITH dados AS (
            SELECT f.tmdb_id, d.data AS data_lancamento, d.ano, d.mes, d.decada,
                   d.parte_guardada, p.tem_franquia, p.origem_coleta, p.status,
                   o.pais_producao, o.idioma_original,
                   f.duracao_min, f.orcamento, f.receita,
                   tf.orcamento_desconhecido, tf.receita_desconhecida,
                   f.n_votos_tmdb, f.popularidade_tmdb, f.nota_tmdb,
                   f.nota_imdb, f.metascore, f.teve_oscar_indicacao,
                   f.teve_oscar_vitoria, f.tem_dado_omdb,
                   CASE
                     WHEN f.orcamento > 0
                      AND NOT tf.orcamento_desconhecido
                      AND NOT tf.receita_desconhecida
                      AND f.receita IS NOT NULL
                     THEN (f.receita - f.orcamento) / f.orcamento
                   END AS roi_bruto,
                   CASE
                     WHEN f.duracao_min IS NULL OR f.duracao_min <= 0 THEN NULL
                     WHEN f.duracao_min <= 90 THEN '1. até 90 min'
                     WHEN f.duracao_min <= 120 THEN '2. mais de 90 a 120 min'
                     ELSE '3. mais de 120 min'
                   END AS faixa_duracao,
                   CASE
                     WHEN d.mes BETWEEN 1 AND 3 THEN '1. Jan-Mar'
                     WHEN d.mes BETWEEN 4 AND 6 THEN '2. Abr-Jun'
                     WHEN d.mes BETWEEN 7 AND 9 THEN '3. Jul-Set'
                     WHEN d.mes BETWEEN 10 AND 12 THEN '4. Out-Dez'
                   END AS janela_lancamento,
                   CASE
                     WHEN f.metascore IS NULL THEN NULL
                     WHEN f.metascore < 40 THEN '1. menos de 40'
                     WHEN f.metascore < 60 THEN '2. 40 a 59'
                     WHEN f.metascore < 80 THEN '3. 60 a 79'
                     ELSE '4. 80 ou mais'
                   END AS faixa_metascore,
                   CASE
                     WHEN f.nota_imdb IS NULL THEN NULL
                     WHEN f.nota_imdb < 6 THEN '1. menos de 6'
                     WHEN f.nota_imdb < 7 THEN '2. 6 a 6,9'
                     WHEN f.nota_imdb < 8 THEN '3. 7 a 7,9'
                     ELSE '4. 8 ou mais'
                   END AS faixa_imdb
            FROM {t['fato_filme']} f
            JOIN {t['dim_data']} d ON f.data_lancamento = d.data
            JOIN {t['dim_perfil']} p USING (perfil_sk)
            JOIN {t['dim_origem']} o USING (origem_sk)
            JOIN trusted_flags tf USING (tmdb_id)
        )
        SELECT dados.*,
               CASE
                 WHEN tem_dado_omdb = 1 AND orcamento IS NOT NULL
                 THEN 'Q' || CAST(
                     NTILE(4) OVER (
                         PARTITION BY parte_guardada, tem_dado_omdb,
                                      (orcamento IS NULL)
                         ORDER BY orcamento, tmdb_id
                     ) AS VARCHAR
                 )
               END AS faixa_orcamento
        FROM dados
        """
    )
    con.execute(
        "CREATE VIEW filmes AS SELECT * FROM base_filmes WHERE NOT parte_guardada"
    )
    con.execute(
        "CREATE VIEW filmes_guardados AS "
        "SELECT * FROM base_filmes WHERE parte_guardada"
    )
    con.execute(
        f"""
        CREATE VIEW filme_genero AS
        SELECT fl.*, g.genero_sk, g.genero_nome, g.grupo_genero
        FROM filmes fl
        JOIN {t['ponte_filme_genero']} b USING (tmdb_id)
        JOIN {t['dim_genero']} g USING (genero_sk)
        """
    )
    con.execute(
        f"""
        CREATE VIEW oscar_genero_decada AS
        SELECT a.*, g.genero_nome, g.grupo_genero
        FROM {t['fato_oscar_genero_decada']} a
        JOIN {t['dim_genero']} g USING (genero_sk)
        """
    )
    _CON = con
    return con


def snapshot_atual() -> dict[str, int | str]:
    con = _get_connection()
    trusted = con.sql(
        f"SELECT COUNT(*) FROM read_parquet({_caminho_sql(TRUSTED)})"
    ).fetchone()[0]
    gold = con.sql(
        f"SELECT COUNT(*) FROM read_parquet({_caminho_sql(GOLD / 'fato_filme.parquet')})"
    ).fetchone()[0]
    exploracao, parte_guardada = con.sql(
        """
        SELECT
            COUNT(*) FILTER (WHERE NOT parte_guardada),
            COUNT(*) FILTER (WHERE parte_guardada)
        FROM base_filmes
        """
    ).fetchone()
    meses_com_dados = con.sql(
        "SELECT COUNT(DISTINCT strftime(data_lancamento, '%Y-%m')) FROM base_filmes"
    ).fetchone()[0]

    inicio = date.fromisoformat(DATA_INICIAL)
    fim = date.fromisoformat(DATA_FINAL)
    meses_total = (fim.year - inicio.year) * 12 + fim.month - inicio.month + 1
    data_snapshot = datetime.fromtimestamp(TRUSTED.stat().st_mtime).date().isoformat()
    return {
        "data": data_snapshot,
        "trusted": trusted,
        "gold": gold,
        "exploracao": exploracao,
        "parte_guardada": parte_guardada,
        "meses_com_dados": meses_com_dados,
        "meses_total": meses_total,
    }


_DIM_FILME = [
    "ano",
    "mes",
    "decada",
    "janela_lancamento",
    "tem_franquia",
    "origem_coleta",
    "status",
    "pais_producao",
    "idioma_original",
    "faixa_orcamento",
    "faixa_duracao",
    "faixa_metascore",
    "faixa_imdb",
    "orcamento_desconhecido",
    "receita_desconhecida",
    "teve_oscar_indicacao",
    "tem_dado_omdb",
]


def _metrica(
    rotulo: str,
    fato: str,
    formula: str,
    filtro: str,
    unidade: str,
    ramo: str,
    tratamento_nulos: str,
    tratamento_zeros: str,
    restricao_soma: str,
    *,
    kpi: bool = False,
    objetivo: str | None = None,
    observacao: str | None = None,
) -> dict[str, object]:
    return {
        "rotulo": rotulo,
        "fato": fato,
        "formula": formula,
        "filtro": filtro,
        "unidade": unidade,
        "kpi": kpi,
        "tipo": "KPI exploratório" if kpi else "medida",
        "ramo_arvore": ramo,
        "tratamento_nulos": tratamento_nulos,
        "tratamento_zeros": tratamento_zeros,
        "restricao_soma": restricao_soma,
        "objetivo": objetivo,
        "observacao": observacao,
    }


CATALOGO: dict[str, object] = {
    "fatos": {
        "filmes": {
            "granularidade": "um filme",
            "origem": "Gold.fato_filme + flags de trusted",
            "populacao": "exploração; exclui a parte guardada",
            "dimensoes": _DIM_FILME,
            "restricao_soma": "não somar medidas não aditivas nem taxas",
        },
        "filme_genero": {
            "granularidade": "um filme em um gênero",
            "origem": "Gold.fato_filme + Gold.ponte_filme_genero",
            "populacao": "exploração; exclui a parte guardada",
            "dimensoes": _DIM_FILME + ["genero_sk", "genero_nome", "grupo_genero"],
            "restricao_soma": (
                "um filme pode aparecer em vários gêneros; não somar contagens, "
                "orçamentos ou receitas entre gêneros"
            ),
        },
        "filmes_guardados": {
            "granularidade": "um filme",
            "origem": "Gold.fato_filme + flags de trusted",
            "populacao": "parte guardada; só consultas explicitamente identificadas",
            "dimensoes": _DIM_FILME,
            "restricao_soma": (
                "população isolada da exploração; usar apenas para validação "
                "ou métricas explicitamente guardadas"
            ),
        },
        "oscar_genero_decada": {
            "granularidade": "um gênero em uma década",
            "origem": "Gold.fato_oscar_genero_decada + Gold.dim_genero",
            "populacao": "exploração com registro OMDB",
            "dimensoes": ["decada", "genero_sk", "genero_nome", "grupo_genero"],
            "restricao_soma": (
                "filmes multigênero e seus orçamentos se repetem entre gêneros; "
                "não somar entre gêneros"
            ),
        },
    },
    "dimensoes": {
        "faixa_orcamento": {
            "ramo_arvore": "nucleo",
            "regra": (
                "NTILE(4) por população (exploração/guardada), só tem_dado_omdb=1 "
                "e orçamento não nulo, ordenado por orcamento, tmdb_id"
            ),
        },
        "faixa_duracao": {
            "ramo_arvore": "nucleo",
            "regra": "até 90 min; mais de 90 a 120 min; mais de 120 min",
        },
        "janela_lancamento": {
            "ramo_arvore": "condicional",
            "regra": "trimestres de calendário; cobertura conforme os dados coletados",
        },
        "faixa_metascore": {
            "ramo_arvore": "condicional",
            "regra": "exige Metascore válido",
        },
        "faixa_imdb": {
            "ramo_arvore": "condicional",
            "regra": "exige nota IMDb válida",
        },
        "tem_franquia": {
            "ramo_arvore": "backlog_anexo",
            "regra": "franquias/P2 fora da matriz principal recalibrada",
        },
        "pais_producao": {
            "ramo_arvore": "backlog_anexo",
            "regra": "fora da matriz principal recalibrada",
        },
        "idioma_original": {
            "ramo_arvore": "backlog_anexo",
            "regra": "fora da matriz principal recalibrada",
        },
        "origem_coleta": {
            "ramo_arvore": "condicional",
            "regra": "usar para contextualizar viés de seleção da coleta",
        },
    },
    "arvore_problemas": {
        "nucleo": [
            "ROI bruto mediano e IQR por gênero",
            "ROI por faixa/quartil de orçamento",
            "retorno marginal entre quartis adjacentes",
            "duração por gênero: faixas amplas e IQR",
        ],
        "condicional": [
            "sazonalidade/janela de lançamento: cobertura conforme os dados coletados",
            "crítica versus público: apenas pares com avaliações válidas",
        ],
        "backlog_anexo": {
            "fora_da_matriz_principal": [
                "elenco e duplas",
                "licenciamento",
                "franquias/P2",
                "país e idioma",
            ],
            "indisponiveis_ou_nao_priorizados": {
                "elenco e duplas": "não modelados como dimensões/fatos na Gold",
                "licenciamento": "não há custo ou contrato de licenciamento na Gold",
                "franquias/P2": "fora da matriz principal recalibrada",
                "país e idioma": "disponíveis como dimensões, mas fora da matriz principal",
            },
        },
    },
    "metricas": {
        "num_filmes": _metrica(
            "Filmes na exploração",
            "filmes",
            "COUNT(*)",
            "TRUE",
            "filmes",
            "nucleo",
            "COUNT conta linhas; nulos de atributos não removem o filme",
            "zero é uma contagem válida",
            "contagem aditiva apenas em partições disjuntas; não somar entre gêneros",
        ),
        "n_base_oscar": _metrica(
            "Filmes com registro OMDB",
            "filmes",
            "COUNT(*)",
            "tem_dado_omdb = 1",
            "filmes",
            "backlog_anexo",
            "sem OMDB fica fora do denominador",
            "contagem zero é válida",
            "não somar entre gêneros; filmes multigênero se repetem",
        ),
        "n_oscar_indicacao": _metrica(
            "Filmes indicados ao Oscar",
            "filmes",
            "SUM(CAST(teve_oscar_indicacao AS DOUBLE))",
            "tem_dado_omdb = 1",
            "filmes",
            "backlog_anexo",
            "sem OMDB fica fora do cálculo",
            "zero indica nenhuma indicação observada no grupo",
            "contagem aditiva em grupos disjuntos; não somar entre gêneros",
        ),
        "taxa_oscar_indicacao": _metrica(
            "Taxa de indicação ao Oscar",
            "filmes",
            "SUM(CAST(teve_oscar_indicacao AS DOUBLE)) / NULLIF(COUNT(*), 0)",
            "tem_dado_omdb = 1",
            "proporção (0–1)",
            "backlog_anexo",
            "sem OMDB fica fora do numerador e denominador",
            "zero é uma taxa válida; denominador zero retorna nulo",
            "não somar taxas; agregar como razão de somas",
        ),
        "orcamento_mediano": _metrica(
            "Orçamento mediano",
            "filmes",
            "MEDIAN(orcamento)",
            "orcamento IS NOT NULL AND NOT orcamento_desconhecido",
            "US$",
            "nucleo",
            "ignora orçamento nulo/desconhecido",
            "zero conhecido não é convertido em nulo",
            "mediana não aditiva; não somar nem tirar média de medianas",
        ),
        "n_orcamento_desconhecido": _metrica(
            "Orçamentos desconhecidos",
            "filmes",
            "COUNT(*)",
            "orcamento_desconhecido",
            "filmes",
            "nucleo",
            "usa a flag explícita da trusted",
            "zero e nulo não são inferidos como equivalentes; a flag prevalece",
            "contagem aditiva em partições disjuntas",
        ),
        "n_receita_desconhecida": _metrica(
            "Receitas desconhecidas",
            "filmes",
            "COUNT(*)",
            "receita_desconhecida",
            "filmes",
            "nucleo",
            "usa a flag explícita da trusted",
            "zero e nulo não são inferidos como equivalentes; a flag prevalece",
            "contagem aditiva em partições disjuntas",
        ),
        "n_roi_validos": _metrica(
            "Filmes com ROI bruto calculável",
            "filmes",
            "COUNT(*)",
            "roi_bruto IS NOT NULL",
            "filmes",
            "nucleo",
            "exige receita conhecida e orçamento conhecido maior que zero",
            "receita zero conhecida conta como ROI de -100%; orçamento zero não divide",
            "contagem aditiva em partições disjuntas; não somar entre gêneros",
        ),
        "roi_mediano": _metrica(
            "ROI bruto mediano",
            "filmes",
            "MEDIAN(roi_bruto)",
            "roi_bruto IS NOT NULL",
            "proporção (0–1; pode ser negativa)",
            "nucleo",
            "ignora retorno não calculável por ausência ou flags de desconhecido",
            "receita zero conhecida equivale a ROI de -100%",
            "mediana não aditiva; não somar nem tirar média de medianas",
            observacao=(
                "proxy de retorno bruto de bilheteria sobre orçamento de produção; "
                "não é lucro nem retorno sobre custo de aquisição/licenciamento"
            ),
        ),
        "roi_iqr": _metrica(
            "Dispersão do ROI bruto (IQR)",
            "filmes",
            "quantile_cont(roi_bruto, 0.75) - quantile_cont(roi_bruto, 0.25)",
            "roi_bruto IS NOT NULL",
            "amplitude interquartil (proporção)",
            "nucleo",
            "usa somente ROI calculável",
            "receita zero conhecida permanece válida",
            "IQR não aditivo; não combinar por soma ou média simples",
            observacao="proxy de retorno bruto, não de lucro ou licenciamento",
        ),
        "roi_mediano_genero": _metrica(
            "ROI bruto mediano por gênero",
            "filme_genero",
            "MEDIAN(roi_bruto)",
            "roi_bruto IS NOT NULL",
            "proporção (0–1; pode ser negativa)",
            "nucleo",
            "ignora ROI não calculável",
            "receita zero conhecida equivale a ROI de -100%",
            "filme multigênero aparece em cada gênero; não somar entre gêneros",
            kpi=True,
            objetivo=(
                "triagem comparativa de retorno bruto por gênero; não representa "
                "retorno de licenciamento da plataforma"
            ),
        ),
        "roi_iqr_genero": _metrica(
            "Dispersão do ROI bruto por gênero (IQR)",
            "filme_genero",
            "quantile_cont(roi_bruto, 0.75) - quantile_cont(roi_bruto, 0.25)",
            "roi_bruto IS NOT NULL",
            "amplitude interquartil (proporção)",
            "nucleo",
            "usa somente ROI calculável",
            "receita zero conhecida permanece válida",
            "não aditivo; filmes multigênero entram em cada grupo",
        ),
        "retorno_bruto_por_orcamento": _metrica(
            "Retorno bruto ponderado por orçamento",
            "filmes",
            "SUM(receita) / NULLIF(SUM(orcamento), 0) - 1",
            "roi_bruto IS NOT NULL",
            "proporção (pode ser negativa)",
            "nucleo",
            "só soma receita e orçamento conhecidos",
            "receita zero conhecida é incluída; orçamento precisa ser positivo",
            "razão de somas; não somar taxas ou agregar médias sem ponderação",
            observacao=(
                "quando agrupado por gênero, filmes multigênero se repetem; "
                "proxy bruto, sem custos de distribuição ou licenciamento"
            ),
        ),
        "duracao_mediana_genero": _metrica(
            "Duração mediana por gênero",
            "filme_genero",
            "MEDIAN(duracao_min)",
            "duracao_min > 0",
            "minutos",
            "nucleo",
            "ignora duração nula ou não positiva",
            "zero/não positiva não é duração válida",
            "mediana não aditiva; não combinar medianas",
        ),
        "duracao_iqr_genero": _metrica(
            "Dispersão da duração por gênero (IQR)",
            "filme_genero",
            "quantile_cont(duracao_min, 0.75) - quantile_cont(duracao_min, 0.25)",
            "duracao_min > 0",
            "minutos",
            "nucleo",
            "usa apenas duração positiva",
            "zero/não positiva fica fora",
            "IQR não aditivo",
        ),
        "n_duracao_genero": _metrica(
            "Filmes com duração válida por gênero",
            "filme_genero",
            "COUNT(*)",
            "duracao_min > 0",
            "pares filme-gênero",
            "nucleo",
            "duração nula ou não positiva fica fora",
            "zero não é duração válida",
            "filmes multigênero se repetem entre gêneros",
        ),
        "n_filmes_janela_lancamento": _metrica(
            "Filmes por janela de lançamento",
            "filmes",
            "COUNT(*)",
            "TRUE",
            "filmes",
            "condicional",
            "data de lançamento nula fica fora pela junção com dim_data",
            "zero é uma contagem válida",
            "contagem aditiva em janelas disjuntas",
            observacao="interpretar sazonalidade considerando a cobertura efetiva da coleta",
        ),
        "taxa_oscar_indicacao_janela": _metrica(
            "Taxa de indicação por janela de lançamento",
            "filmes",
            "SUM(CAST(teve_oscar_indicacao AS DOUBLE)) / NULLIF(COUNT(*), 0)",
            "tem_dado_omdb = 1",
            "proporção (0–1)",
            "condicional",
            "sem OMDB fica fora; mês deriva da data de lançamento",
            "zero é válido; denominador vazio retorna nulo",
            "não somar taxas; usar razão de somas",
            observacao="a cobertura da coleta limita a interpretação sazonal",
        ),
        "n_critica_publico_validos": _metrica(
            "Filmes com crítica e nota IMDb válidas",
            "filmes",
            "COUNT(*)",
            "tem_dado_omdb = 1 AND metascore BETWEEN 0 AND 100 "
            "AND nota_imdb BETWEEN 0 AND 10",
            "filmes",
            "condicional",
            "exige ambas as avaliações válidas",
            "nota zero não é tratada como ausente pelo catálogo",
            "contagem aditiva em grupos disjuntos",
        ),
        "correlacao_critica_publico": _metrica(
            "Correlação Metascore–IMDb",
            "filmes",
            "corr(metascore, nota_imdb)",
            "tem_dado_omdb = 1 AND metascore BETWEEN 0 AND 100 "
            "AND nota_imdb BETWEEN 0 AND 10",
            "correlação (-1–1)",
            "condicional",
            "usa somente pares de notas válidas",
            "valores numéricos zero, se presentes, são mantidos",
            "correlação não aditiva; recalcular no grupo completo",
        ),
        "roi_mediano_guardada_q4": _metrica(
            "ROI bruto mediano no Q4 guardado",
            "filmes_guardados",
            "MEDIAN(roi_bruto)",
            "faixa_orcamento = 'Q4' AND roi_bruto IS NOT NULL",
            "proporção (0–1; pode ser negativa)",
            "nucleo",
            "somente ROI calculável",
            "receita zero conhecida equivale a ROI de -100%",
            "mediana não aditiva; população pequena e isolada",
            observacao="validação descritiva; cautela especial pelo tamanho do Q4 guardado",
        ),
        "roi_iqr_guardada_q4": _metrica(
            "Dispersão do ROI bruto no Q4 guardado (IQR)",
            "filmes_guardados",
            "quantile_cont(roi_bruto, 0.75) - quantile_cont(roi_bruto, 0.25)",
            "faixa_orcamento = 'Q4' AND roi_bruto IS NOT NULL",
            "amplitude interquartil (proporção)",
            "nucleo",
            "somente ROI calculável",
            "receita zero conhecida permanece válida",
            "IQR não aditivo; população pequena e isolada",
            observacao="descritivo, não confirma efeito causal nem hipótese P2",
        ),
        "nota_imdb_media": _metrica(
            "Nota IMDb média",
            "filmes",
            "AVG(nota_imdb)",
            "tem_dado_omdb = 1 AND nota_imdb IS NOT NULL",
            "nota (0–10)",
            "condicional",
            "ignora nota ausente",
            "preserva qualquer nota numérica zero",
            "não somar notas para interpretação; média precisa de contagem válida",
        ),
        "metascore_medio": _metrica(
            "Metascore médio",
            "filmes",
            "AVG(metascore)",
            "tem_dado_omdb = 1 AND metascore IS NOT NULL",
            "nota (0–100)",
            "condicional",
            "ignora Metascore ausente",
            "preserva qualquer nota numérica zero",
            "não somar notas para interpretação; média precisa de contagem válida",
        ),
        "n_base_oscar_genero": _metrica(
            "Pares filme-gênero com OMDB",
            "filme_genero",
            "COUNT(*)",
            "tem_dado_omdb = 1",
            "pares filme-gênero",
            "backlog_anexo",
            "sem OMDB fica fora",
            "zero é contagem válida",
            "não soma para número de filmes únicos; cada título pode repetir",
        ),
        "n_oscar_indicacao_genero": _metrica(
            "Pares filme-gênero com indicação ao Oscar",
            "filme_genero",
            "SUM(CAST(teve_oscar_indicacao AS DOUBLE))",
            "tem_dado_omdb = 1",
            "pares filme-gênero",
            "backlog_anexo",
            "sem OMDB fica fora do cálculo",
            "zero indica nenhuma indicação observada no grupo",
            "não somar entre gêneros; filmes multigênero se repetem",
        ),
        "taxa_oscar_indicacao_genero": _metrica(
            "Taxa de indicação por gênero",
            "filme_genero",
            "SUM(CAST(teve_oscar_indicacao AS DOUBLE)) / NULLIF(COUNT(*), 0)",
            "tem_dado_omdb = 1",
            "proporção (0–1)",
            "backlog_anexo",
            "sem OMDB fica fora",
            "zero é válido; denominador zero retorna nulo",
            "não somar taxas; filmes multigênero repetem entre grupos",
        ),
        "taxa_oscar_indicacao_agregada": _metrica(
            "Taxa agregada por gênero e década",
            "oscar_genero_decada",
            "SUM(CAST(n_oscar_indicacao AS DOUBLE)) / NULLIF(SUM(n_filmes), 0)",
            "TRUE",
            "proporção (0–1)",
            "backlog_anexo",
            "usa as contagens já pré-agregadas",
            "denominador zero retorna nulo",
            "razão de somas correta dentro dos grupos; não somar entre gêneros",
        ),
        "nota_imdb_media_agregada": _metrica(
            "Nota IMDb média agregada por gênero e década",
            "oscar_genero_decada",
            "SUM(soma_nota_imdb) / NULLIF(SUM(n_com_nota_imdb), 0)",
            "TRUE",
            "nota (0–10)",
            "backlog_anexo",
            "divide apenas pela contagem com nota válida",
            "nulo não vira zero",
            "média ponderada correta dentro dos grupos; não somar entre gêneros",
        ),
    },
    "consultas_especiais": {
        "retorno_marginal": {
            "tipo": "medida",
            "kpi": False,
            "funcao": "consulta_retorno_marginal(populacao='exploracao'|'guardada')",
            "formula": "Δ soma(receita) / Δ soma(orcamento) entre quartis adjacentes",
            "fato": "filmes ou filmes_guardados",
            "unidade": "US$ de receita bruta incremental / US$ de orçamento incremental",
            "ramo_arvore": "nucleo",
            "filtro": "receita e orçamento conhecidos; orçamento positivo",
            "tratamento_nulos": "quartil sem retorno válido produz valor nulo",
            "tratamento_zeros": "receita zero conhecida é incluída",
            "restricao_soma": (
                "proxy observacional por quartil, não efeito causal; Q4 guardado "
                "exige cautela pelo tamanho da amostra"
            ),
        }
    },
}


def consulta(metricas, agrupamento=(), recorte="TRUE"):
    """Calcula métricas declaradas no catálogo usando dimensões permitidas."""
    con = _get_connection()
    if isinstance(metricas, str):
        metricas = [metricas]
    if not metricas:
        raise ValueError("Informe ao menos uma métrica para consulta().")

    agrupamento = list(agrupamento)
    partes = []
    for nome in metricas:
        if nome not in CATALOGO["metricas"]:
            raise ValueError(f"Métrica desconhecida no catálogo: '{nome}'.")
        metrica = CATALOGO["metricas"][nome]
        fato = metrica["fato"]
        dimensoes = CATALOGO["fatos"][fato]["dimensoes"]
        invalidas = sorted(set(agrupamento) - set(dimensoes))
        if invalidas:
            raise ValueError(
                f"{nome} (fato '{fato}', granularidade "
                f"'{CATALOGO['fatos'][fato]['granularidade']}') "
                f"não se agrupa por {invalidas}."
            )
        colunas = ", ".join([*agrupamento, f"{metrica['formula']} AS {nome}"])
        filtro = metrica["filtro"]
        partes.append(
            f"(SELECT {colunas} FROM {fato} "
            f"WHERE ({filtro}) AND ({recorte}) GROUP BY ALL)"
        )

    if len(partes) == 1:
        sql = f"SELECT * FROM {partes[0]} AS p0"
    elif not agrupamento:
        sql = "SELECT * FROM " + " CROSS JOIN ".join(
            f"{parte} AS p{i}" for i, parte in enumerate(partes)
        )
    else:
        colunas = [
            "COALESCE("
            + ", ".join(f"p{i}.{coluna}" for i in range(len(partes)))
            + f") AS {coluna}"
            for coluna in agrupamento
        ]
        colunas.extend(f"p{i}.{nome}" for i, nome in enumerate(metricas))
        from_clause = f"{partes[0]} AS p0"
        for i in range(1, len(partes)):
            on = " AND ".join(
                f"p0.{coluna} IS NOT DISTINCT FROM p{i}.{coluna}"
                for coluna in agrupamento
            )
            from_clause += f" FULL OUTER JOIN {partes[i]} AS p{i} ON {on}"
        sql = f"SELECT {', '.join(colunas)} FROM {from_clause}"

    if agrupamento:
        sql += " ORDER BY ALL"
    resultado = con.sql(sql).df()
    if agrupamento or len(metricas) > 1:
        return resultado
    return resultado[metricas[0]].item()


def variacao_anual(metrica: str, atual: float, anterior: float) -> tuple[float, str]:
    """Calcula a variação anual em p.p. para taxas e em % para outras métricas."""
    if metrica not in CATALOGO["metricas"]:
        raise ValueError(f"Métrica desconhecida no catálogo: '{metrica}'.")

    valor_atual, valor_anterior = float(atual), float(anterior)
    if not math.isfinite(valor_atual) or not math.isfinite(valor_anterior):
        raise ValueError("A variação anual exige valores finitos.")
    if metrica == "taxa_oscar_indicacao":
        return (valor_atual - valor_anterior) * 100, "p.p."
    if valor_anterior == 0:
        raise ValueError(
            f"Não é possível calcular variação percentual de {metrica}: "
            "o valor do ano anterior é zero."
        )
    return (valor_atual / valor_anterior - 1) * 100, "%"


def consulta_retorno_marginal(
    populacao: Literal["exploracao", "guardada"] = "exploracao",
):
    """Calcula Δ receita bruta / Δ orçamento entre quartis adjacentes."""
    views = {"exploracao": "filmes", "guardada": "filmes_guardados"}
    if populacao not in views:
        raise ValueError("populacao deve ser 'exploracao' ou 'guardada'.")

    con = _get_connection()
    view = views[populacao]
    return con.sql(
        f"""
        WITH resumo AS (
            SELECT faixa_orcamento,
                   COUNT(*) AS n_filmes_com_orcamento,
                   COUNT(roi_bruto) AS n_roi_validos,
                   SUM(CASE WHEN roi_bruto IS NOT NULL THEN orcamento END)
                       AS soma_orcamento,
                   SUM(CASE WHEN roi_bruto IS NOT NULL THEN receita END)
                       AS soma_receita
            FROM {view}
            WHERE faixa_orcamento IS NOT NULL
            GROUP BY faixa_orcamento
        ), defasado AS (
            SELECT *,
                   LAG(soma_orcamento) OVER (ORDER BY faixa_orcamento)
                       AS soma_orcamento_anterior,
                   LAG(soma_receita) OVER (ORDER BY faixa_orcamento)
                       AS soma_receita_anterior
            FROM resumo
        )
        SELECT faixa_orcamento,
               n_filmes_com_orcamento,
               n_roi_validos,
               soma_orcamento - soma_orcamento_anterior AS delta_orcamento,
               soma_receita - soma_receita_anterior AS delta_receita,
               (soma_receita - soma_receita_anterior)
                   / NULLIF(soma_orcamento - soma_orcamento_anterior, 0)
                   AS retorno_marginal
        FROM defasado
        ORDER BY faixa_orcamento
        """
    ).df()


def _igual(a, b, tolerancia=1e-9) -> bool:
    def es_nulo(valor) -> bool:
        if valor is None:
            return True
        try:
            return math.isnan(float(valor))
        except (TypeError, ValueError):
            return False

    if es_nulo(a) or es_nulo(b):
        return es_nulo(a) and es_nulo(b)
    return math.isclose(float(a), float(b), rel_tol=tolerancia, abs_tol=tolerancia)


def _conferir_grupos(
    con: duckdb.DuckDBPyConnection,
    nome: str,
    metricas: list[str],
    agrupamento: list[str],
    sql_direto: str,
) -> None:
    """Compara a API do catálogo com cálculo direto nas tabelas Gold/trusted."""
    catalogo = consulta(metricas, agrupamento)
    direto = con.sql(sql_direto).fetchall()
    n_chaves = len(agrupamento)
    esperados = {
        tuple(linha[:n_chaves]): tuple(linha[n_chaves:])
        for linha in direto
    }
    observados = {
        tuple(linha[:n_chaves]): tuple(linha[n_chaves:])
        for linha in catalogo.itertuples(index=False, name=None)
    }
    if esperados.keys() != observados.keys():
        raise RuntimeError(f"{nome}: grupos do catálogo diferem do cálculo direto.")
    for chave, valores in esperados.items():
        for coluna, esperado, observado in zip(metricas, valores, observados[chave]):
            if not _igual(esperado, observado):
                raise RuntimeError(
                    f"{nome}/{chave}/{coluna}: catálogo={observado}, direto={esperado}."
                )


def _conferir_retorno_marginal(
    con: duckdb.DuckDBPyConnection,
    populacao: Literal["exploracao", "guardada"],
) -> int:
    parte = "TRUE" if populacao == "guardada" else "FALSE"
    direto = con.sql(
        f"""
        WITH candidatos AS (
            SELECT f.tmdb_id, d.parte_guardada, f.orcamento, f.receita,
                   tf.orcamento_desconhecido, tf.receita_desconhecida,
                   CASE
                     WHEN f.orcamento > 0
                      AND NOT tf.orcamento_desconhecido
                      AND NOT tf.receita_desconhecida
                      AND f.receita IS NOT NULL
                     THEN TRUE ELSE FALSE
                   END AS roi_valido,
                   NTILE(4) OVER (
                       PARTITION BY d.parte_guardada
                       ORDER BY f.orcamento, f.tmdb_id
                   ) AS quartil
            FROM {_caminho_sql(GOLD / "fato_filme.parquet")} f
            JOIN {_caminho_sql(GOLD / "dim_data.parquet")} d
              ON f.data_lancamento = d.data
            JOIN read_parquet({_caminho_sql(TRUSTED)}) tf USING (tmdb_id)
            WHERE f.tem_dado_omdb = 1 AND f.orcamento IS NOT NULL
        ), resumo AS (
            SELECT 'Q' || CAST(quartil AS VARCHAR) AS faixa_orcamento,
                   COUNT(*) AS n_filmes_com_orcamento,
                   COUNT(*) FILTER (WHERE roi_valido) AS n_roi_validos,
                   SUM(CASE WHEN roi_valido THEN orcamento END) AS soma_orcamento,
                   SUM(CASE WHEN roi_valido THEN receita END) AS soma_receita
            FROM candidatos
            WHERE parte_guardada = {parte}
            GROUP BY quartil
        ), defasado AS (
            SELECT *,
                   LAG(soma_orcamento) OVER (ORDER BY faixa_orcamento)
                       AS soma_orcamento_anterior,
                   LAG(soma_receita) OVER (ORDER BY faixa_orcamento)
                       AS soma_receita_anterior
            FROM resumo
        )
        SELECT faixa_orcamento,
               n_filmes_com_orcamento,
               n_roi_validos,
               soma_orcamento - soma_orcamento_anterior AS delta_orcamento,
               soma_receita - soma_receita_anterior AS delta_receita,
               (soma_receita - soma_receita_anterior)
                   / NULLIF(soma_orcamento - soma_orcamento_anterior, 0)
                   AS retorno_marginal
        FROM defasado
        ORDER BY faixa_orcamento
        """
    ).fetchall()
    catalogado = consulta_retorno_marginal(populacao).itertuples(
        index=False, name=None
    )
    observado = list(catalogado)
    colunas_numericas = (
        "n_filmes_com_orcamento",
        "n_roi_validos",
        "delta_orcamento",
        "delta_receita",
        "retorno_marginal",
    )
    if len(direto) != len(observado):
        raise RuntimeError(
            f"Retorno marginal/{populacao}: número de quartis diverge "
            "do cálculo direto."
        )
    for linha_direta, linha_catalogada in zip(direto, observado):
        faixa = linha_direta[0]
        if linha_catalogada[0] != faixa:
            raise RuntimeError(
                f"Retorno marginal/{populacao}: quartis do catálogo "
                "diferem do cálculo direto."
            )
        for coluna, esperado, valor in zip(
            colunas_numericas, linha_direta[1:], linha_catalogada[1:]
        ):
            if not _igual(esperado, valor):
                raise RuntimeError(
                    f"Retorno marginal/{populacao}/{faixa}/{coluna}: "
                    f"catálogo={valor}, direto={esperado}."
                )
    return len(direto)


def _conferir_quartis(con: duckdb.DuckDBPyConnection) -> int:
    """Valida NTILE contra ordenação Python estável equivalente à análise."""
    linhas = con.sql(
        """
        SELECT tmdb_id, orcamento, tem_dado_omdb, parte_guardada, faixa_orcamento
        FROM base_filmes
        ORDER BY parte_guardada, tmdb_id
        """
    ).fetchall()
    por_populacao: dict[bool, list[tuple[int, float]]] = {False: [], True: []}
    atual = {linha[0]: linha[4] for linha in linhas}
    for tmdb_id, orcamento, tem_omdb, guardada, _ in linhas:
        if tem_omdb == 1 and orcamento is not None:
            por_populacao[bool(guardada)].append((tmdb_id, float(orcamento)))

    esperado: dict[int, str] = {}
    for grupo in por_populacao.values():
        grupo.sort(key=lambda linha: (linha[1], linha[0]))
        n = len(grupo)
        if n < 4:
            raise RuntimeError("Não há quatro orçamentos elegíveis para formar quartis.")
        quociente, resto = divmod(n, 4)
        primeira_fronteira = (quociente + 1) * resto
        for posicao, (tmdb_id, _) in enumerate(grupo):
            if posicao < primeira_fronteira:
                quartil = posicao // (quociente + 1) + 1
            else:
                quartil = resto + (posicao - primeira_fronteira) // quociente + 1
            esperado[tmdb_id] = f"Q{quartil}"

    divergentes = [
        tmdb_id
        for tmdb_id, faixa in atual.items()
        if faixa != esperado.get(tmdb_id)
    ]
    if divergentes:
        raise RuntimeError(
            "Quartis do catálogo divergem da ordenação por orçamento e tmdb_id: "
            f"{len(divergentes)} filme(s)."
        )
    return len(esperado)


def conferir(verbose=True):
    """Confere snapshot, dimensões, flags e métricas contra trusted e Gold."""
    con = _get_connection()

    def log(*args, **kwargs):
        if verbose:
            print(*args, **kwargs)

    caminhos = {
        nome: _caminho_sql(GOLD / f"{nome}.parquet") for nome in TABELAS_GOLD
    }

    snapshot = snapshot_atual()
    trusted_n = snapshot["trusted"]
    gold_n = snapshot["gold"]
    exploracao_n = snapshot["exploracao"]
    guardada_n = snapshot["parte_guardada"]
    log(
        f"[1] snapshot {snapshot['data']}: trusted={trusted_n}, fato_filme={gold_n}, "
        f"exploração={exploracao_n}, guardada={guardada_n}; filmes em "
        f"{snapshot['meses_com_dados']}/{snapshot['meses_total']} meses configurados"
    )
    if trusted_n != gold_n:
        raise RuntimeError(
            "As camadas trusted/Gold têm contagens diferentes: "
            f"{trusted_n} trusted e {gold_n} na fato_filme."
        )
    if exploracao_n + guardada_n != gold_n:
        raise RuntimeError(
            "A partição entre exploração e parte guardada não corresponde "
            f"à fato_filme: {exploracao_n} + {guardada_n} != {gold_n}."
        )

    desconhecidos = con.sql(
        f"""
        SELECT
            SUM(CASE WHEN t.orcamento_desconhecido != (f.orcamento IS NULL)
                     THEN 1 ELSE 0 END),
            SUM(CASE WHEN t.receita_desconhecida != (f.receita IS NULL)
                     THEN 1 ELSE 0 END)
        FROM {caminhos['fato_filme']} f
        JOIN trusted_flags t USING (tmdb_id)
        """
    ).fetchone()
    log(
        f"[2] flags trusted x nulos Gold: orçamento={desconhecidos[0]}, "
        f"receita={desconhecidos[1]} divergência(s)"
    )
    if desconhecidos != (0, 0):
        raise RuntimeError(
            "As flags de orçamento/receita desconhecidos não correspondem "
            "aos nulos da fato_filme."
        )

    total_fato = gold_n
    guardados = guardada_n
    na_view = consulta("num_filmes")
    log(f"[3] fato_filme={total_fato}; guardados={guardados}; view filmes={na_view}")
    if na_view + guardados != total_fato:
        raise RuntimeError("A view filmes perdeu ou repetiu filmes.")

    quartis_verificados = _conferir_quartis(con)
    log(
        f"[4] quartis: {quartis_verificados} filme(s) elegível(is); "
        "desempate estável por tmdb_id conferido"
    )

    n_direto, base_direta = con.sql(
        f"""
        SELECT SUM(CAST(f.teve_oscar_indicacao AS DOUBLE)), COUNT(*)
        FROM {caminhos['fato_filme']} f
        JOIN {caminhos['dim_data']} d ON f.data_lancamento = d.data
        WHERE NOT d.parte_guardada AND f.tem_dado_omdb = 1
        """
    ).fetchone()
    n_catalogo = consulta("n_oscar_indicacao")
    base_catalogo = consulta("n_base_oscar")
    log(
        f"[5] Oscar: indicação catálogo={n_catalogo}/direto={n_direto}; "
        f"base catálogo={base_catalogo}/direto={base_direta}"
    )
    if n_catalogo != n_direto or base_catalogo != base_direta:
        raise RuntimeError("Métricas de indicação divergem da fato_filme.")

    metricas_nucleo = [
        "roi_mediano",
        "roi_iqr",
        "n_roi_validos",
        "retorno_bruto_por_orcamento",
        "orcamento_mediano",
    ]
    nucleo_catalogo = consulta(metricas_nucleo)
    nucleo_direto = con.sql(
        f"""
        WITH base AS (
            SELECT f.orcamento, f.receita, tf.orcamento_desconhecido,
                   tf.receita_desconhecida,
                   CASE
                     WHEN f.orcamento > 0
                      AND NOT tf.orcamento_desconhecido
                      AND NOT tf.receita_desconhecida
                      AND f.receita IS NOT NULL
                     THEN (f.receita - f.orcamento) / f.orcamento
                   END AS roi_bruto
            FROM {caminhos['fato_filme']} f
            JOIN {caminhos['dim_data']} d ON f.data_lancamento = d.data
            JOIN read_parquet({_caminho_sql(TRUSTED)}) tf USING (tmdb_id)
            WHERE NOT d.parte_guardada
        )
        SELECT MEDIAN(roi_bruto) AS roi_mediano,
               quantile_cont(roi_bruto, 0.75)
                 - quantile_cont(roi_bruto, 0.25) AS roi_iqr,
               COUNT(roi_bruto) AS n_roi_validos,
               SUM(CASE WHEN roi_bruto IS NOT NULL THEN receita END)
                 / NULLIF(
                     SUM(CASE WHEN roi_bruto IS NOT NULL THEN orcamento END),
                     0
                 ) - 1 AS retorno_bruto_por_orcamento,
               MEDIAN(
                   CASE
                     WHEN orcamento IS NOT NULL
                      AND NOT orcamento_desconhecido
                     THEN orcamento
                   END
               ) AS orcamento_mediano
        FROM base
        """
    ).fetchone()
    for metrica, esperado in zip(metricas_nucleo, nucleo_direto):
        observado = nucleo_catalogo.iloc[0][metrica]
        if not _igual(esperado, observado):
            raise RuntimeError(
                f"Núcleo/{metrica}: catálogo={observado}, direto={esperado}."
            )
    log("[6] cinco indicadores agregados do núcleo conferidos diretamente na Gold/trusted")

    metricas_anuais = [
        "taxa_oscar_indicacao",
        "n_oscar_indicacao",
        "num_filmes",
        "orcamento_mediano",
        "metascore_medio",
    ]
    direto_anual = f"""
        SELECT d.ano,
               SUM(
                   CASE WHEN f.tem_dado_omdb = 1
                        THEN CAST(f.teve_oscar_indicacao AS DOUBLE) END
               ) / NULLIF(
                   COUNT(*) FILTER (WHERE f.tem_dado_omdb = 1), 0
               ) AS taxa_oscar_indicacao,
               SUM(
                   CASE WHEN f.tem_dado_omdb = 1
                        THEN CAST(f.teve_oscar_indicacao AS DOUBLE) END
               ) AS n_oscar_indicacao,
               COUNT(*) AS num_filmes,
               MEDIAN(
                   CASE
                     WHEN f.orcamento IS NOT NULL
                      AND NOT tf.orcamento_desconhecido
                     THEN f.orcamento
                   END
               ) AS orcamento_mediano,
               AVG(
                   CASE WHEN f.tem_dado_omdb = 1 AND f.metascore IS NOT NULL
                        THEN f.metascore END
               ) AS metascore_medio
        FROM {caminhos['fato_filme']} f
        JOIN {caminhos['dim_data']} d ON f.data_lancamento = d.data
        JOIN read_parquet({_caminho_sql(TRUSTED)}) tf USING (tmdb_id)
        WHERE NOT d.parte_guardada
        GROUP BY d.ano
        ORDER BY d.ano
    """
    _conferir_grupos(
        con,
        "cartões anuais 2021/2022",
        metricas_anuais,
        ["ano"],
        direto_anual,
    )
    log("[7] cinco cartões anuais conferidos diretamente na Gold/trusted, incluindo 2021/2022")

    direto_generos = f"""
        SELECT g.genero_nome,
               COUNT(*) AS n_base_oscar_genero,
               SUM(CAST(f.teve_oscar_indicacao AS DOUBLE))
                   AS n_oscar_indicacao_genero,
               SUM(CAST(f.teve_oscar_indicacao AS DOUBLE)) / NULLIF(COUNT(*), 0)
                   AS taxa_oscar_indicacao_genero
        FROM {caminhos['fato_filme']} f
        JOIN {caminhos['dim_data']} d ON f.data_lancamento = d.data
        JOIN {caminhos['ponte_filme_genero']} p USING (tmdb_id)
        JOIN {caminhos['dim_genero']} g USING (genero_sk)
        WHERE NOT d.parte_guardada AND f.tem_dado_omdb = 1
        GROUP BY g.genero_nome
        ORDER BY g.genero_nome
    """
    _conferir_grupos(
        con,
        "Oscar por gênero",
        [
            "n_base_oscar_genero",
            "n_oscar_indicacao_genero",
            "taxa_oscar_indicacao_genero",
        ],
        ["genero_nome"],
        direto_generos,
    )
    log("[8] contagens e taxas de Oscar por gênero conferidas diretamente na Gold")

    direto_roi = f"""
        SELECT g.genero_nome,
               MEDIAN((f.receita - f.orcamento) / f.orcamento)
                   AS roi_mediano_genero,
               quantile_cont((f.receita - f.orcamento) / f.orcamento, 0.75)
                 - quantile_cont((f.receita - f.orcamento) / f.orcamento, 0.25)
                   AS roi_iqr_genero
        FROM {caminhos['fato_filme']} f
        JOIN {caminhos['dim_data']} d ON f.data_lancamento = d.data
        JOIN {caminhos['ponte_filme_genero']} p USING (tmdb_id)
        JOIN {caminhos['dim_genero']} g USING (genero_sk)
        JOIN trusted_flags t USING (tmdb_id)
        WHERE NOT d.parte_guardada
          AND f.orcamento > 0
          AND f.receita IS NOT NULL
          AND NOT t.orcamento_desconhecido
          AND NOT t.receita_desconhecida
        GROUP BY g.genero_nome
        ORDER BY g.genero_nome
    """
    _conferir_grupos(
        con,
        "ROI por gênero",
        ["roi_mediano_genero", "roi_iqr_genero"],
        ["genero_nome"],
        direto_roi,
    )
    log("[9] ROI mediano e IQR por gênero conferidos diretamente na Gold/trusted")

    direto_duracao = f"""
        SELECT g.genero_nome,
               MEDIAN(f.duracao_min) AS duracao_mediana_genero,
               quantile_cont(f.duracao_min, 0.75)
                 - quantile_cont(f.duracao_min, 0.25) AS duracao_iqr_genero
        FROM {caminhos['fato_filme']} f
        JOIN {caminhos['dim_data']} d ON f.data_lancamento = d.data
        JOIN {caminhos['ponte_filme_genero']} p USING (tmdb_id)
        JOIN {caminhos['dim_genero']} g USING (genero_sk)
        WHERE NOT d.parte_guardada AND f.duracao_min > 0
        GROUP BY g.genero_nome
        ORDER BY g.genero_nome
    """
    _conferir_grupos(
        con,
        "Duração por gênero",
        ["duracao_mediana_genero", "duracao_iqr_genero"],
        ["genero_nome"],
        direto_duracao,
    )
    log("[10] mediana e IQR de duração por gênero conferidos diretamente na Gold")

    marginal_exploracao = _conferir_retorno_marginal(con, "exploracao")
    marginal_guardada = _conferir_retorno_marginal(con, "guardada")
    log(
        "[11] retorno marginal por quartil conferido numericamente contra Gold/trusted: "
        f"{marginal_exploracao} exploração, {marginal_guardada} guardada"
    )
    log("conferências OK")


def imprimir_catalogo():
    print(f"SNAPSHOT LOCAL: {snapshot_atual()}")
    print("\nFATOS")
    for nome, fato in CATALOGO["fatos"].items():
        print(
            f"  {nome:22s} {fato['granularidade']:26s} "
            f"população: {fato['populacao']}"
        )
        print(f"    restrição: {fato['restricao_soma']}")

    print("\nMÉTRICAS")
    for nome, metrica in CATALOGO["metricas"].items():
        classe = "KPI" if metrica["kpi"] else "medida"
        print(
            f"  {classe:6s} {nome:34s} fato={metrica['fato']:22s} "
            f"ramo={metrica['ramo_arvore']}"
        )
        print(
            f"    {metrica['formula']} | filtro: {metrica['filtro']} | "
            f"unidade: {metrica['unidade']}"
        )
        print(
            f"    nulos: {metrica['tratamento_nulos']} | "
            f"zeros: {metrica['tratamento_zeros']}"
        )
        print(f"    soma: {metrica['restricao_soma']}")
        if metrica["objetivo"]:
            print(f"    objetivo: {metrica['objetivo']}")
        if metrica["observacao"]:
            print(f"    observação: {metrica['observacao']}")

    print("\nCONSULTAS ESPECIAIS")
    for nome, consulta_especial in CATALOGO["consultas_especiais"].items():
        print(
            f"  {nome}: {consulta_especial['formula']} "
            f"({consulta_especial['unidade']})"
        )
        print(f"    usar {consulta_especial['funcao']}")


if __name__ == "__main__":
    imprimir_catalogo()
    print()
    conferir()
