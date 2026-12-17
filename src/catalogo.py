"""Catálogo de métricas do projeto de filmes (Etapa 3 — da Gold ao cliente).

Regra do jogo: toda métrica é definida UMA vez aqui (fórmula + filtro da
definição) e calculada pela função consulta(), lendo só de data/gold/.
Nenhuma linha é corrigida neste arquivo: aqui só se junta, agrega e divide.

Rodar da raiz do projeto:  uv run python src/catalogo.py
"""

from __future__ import annotations

from pathlib import Path

import duckdb

GOLD = Path("data/gold")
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


def _get_connection() -> duckdb.DuckDBPyConnection:
    """Inicializa (sob demanda) a conexão DuckDB e as views sobre data/gold/."""
    global _CON
    if _CON is not None:
        return _CON

    caminhos = {n: GOLD / f"{n}.parquet" for n in TABELAS_GOLD}
    ausentes = [str(p) for p in caminhos.values() if not p.is_file()]
    if ausentes:
        raise FileNotFoundError(
            "Tabela(s) Gold não encontrada(s). Execute src/model.py antes: "
            + ", ".join(ausentes)
        )

    t = {n: f"'{p.as_posix()}'" for n, p in caminhos.items()}
    con = duckdb.connect()

    # Granularidade: um filme. A parte guardada (dim_data.parte_guardada) fica de
    # fora: ela só pode ser usada na Etapa 3, para confirmar ou derrubar hipóteses.
    con.sql(
        f"""
        CREATE VIEW filmes AS
        SELECT f.tmdb_id, d.ano, d.decada,
               p.tem_franquia, p.origem_coleta, p.status,
               o.pais_producao, o.idioma_original,
               f.orcamento, f.receita, f.nota_imdb, f.metascore,
               f.teve_oscar_indicacao, f.teve_oscar_vitoria, f.tem_dado_omdb,
               CASE WHEN f.orcamento IS NULL THEN NULL
                    ELSE 'Q' || CAST(NTILE(4) OVER (PARTITION BY (f.orcamento IS NULL)
                                                    ORDER BY f.orcamento) AS VARCHAR)
               END AS faixa_orcamento,
               CASE WHEN f.metascore IS NULL THEN NULL
                    WHEN f.metascore < 40 THEN '1. menos de 40'
                    WHEN f.metascore < 60 THEN '2. 40 a 59'
                    WHEN f.metascore < 80 THEN '3. 60 a 79'
                    ELSE '4. 80 ou mais' END AS faixa_metascore,
               CASE WHEN f.nota_imdb IS NULL THEN NULL
                    WHEN f.nota_imdb < 6 THEN '1. menos de 6'
                    WHEN f.nota_imdb < 7 THEN '2. 6 a 6,9'
                    WHEN f.nota_imdb < 8 THEN '3. 7 a 7,9'
                    ELSE '4. 8 ou mais' END AS faixa_imdb
        FROM {t['fato_filme']} f
        JOIN {t['dim_data']} d ON f.data_lancamento = d.data
        JOIN {t['dim_perfil']} p USING (perfil_sk)
        JOIN {t['dim_origem']} o USING (origem_sk)
        WHERE NOT d.parte_guardada
        """
    )

    # Granularidade: um filme EM UM gênero. Um filme com 3 gêneros aparece 3 vezes.
    con.sql(
        f"""
        CREATE VIEW filme_genero AS
        SELECT fl.*, g.genero_sk, g.genero_nome, g.grupo_genero
        FROM filmes fl
        JOIN {t['ponte_filme_genero']} b USING (tmdb_id)
        JOIN {t['dim_genero']} g USING (genero_sk)
        """
    )

    # Granularidade: um gênero em uma década (fato agregada, já pré-somada).
    con.sql(
        f"""
        CREATE VIEW oscar_genero_decada AS
        SELECT a.*, g.genero_nome, g.grupo_genero
        FROM {t['fato_oscar_genero_decada']} a
        JOIN {t['dim_genero']} g USING (genero_sk)
        """
    )

    _CON = con
    return _CON


# ---------------------------------------------------------------------------
# CATÁLOGO
# ---------------------------------------------------------------------------
_DIM_FILME = [
    "ano",
    "decada",
    "tem_franquia",
    "origem_coleta",
    "status",
    "pais_producao",
    "idioma_original",
    "faixa_orcamento",
    "faixa_metascore",
    "faixa_imdb",
    "teve_oscar_indicacao",
    "tem_dado_omdb",
]

CATALOGO = {
    "fatos": {
        "filmes": {"granularidade": "um filme", "dimensoes": _DIM_FILME},
        "filme_genero": {
            "granularidade": "um filme em um gênero",
            "dimensoes": _DIM_FILME + ["genero_nome", "grupo_genero"],
        },
        "oscar_genero_decada": {
            "granularidade": "um gênero em uma década",
            "dimensoes": ["decada", "genero_nome", "grupo_genero"],
        },
    },
    "metricas": {
        # ---- fato filmes -------------------------------------------------
        "num_filmes": {
            "fato": "filmes",
            "formula": "COUNT(*)",
            "unidade": "filmes",
            "kpi": False,
        },
        "n_base_oscar": {
            "fato": "filmes",
            "formula": "COUNT(*)",
            "filtro": "tem_dado_omdb = 1",
            "unidade": "filmes",
            "kpi": False,
        },
        "n_oscar_indicacao": {
            "fato": "filmes",
            "formula": "SUM(CAST(teve_oscar_indicacao AS DOUBLE))",
            "filtro": "tem_dado_omdb = 1",
            "unidade": "filmes",
            "kpi": False,
        },
        "taxa_oscar_indicacao": {
            "fato": "filmes",
            "formula": "SUM(CAST(teve_oscar_indicacao AS DOUBLE)) / NULLIF(COUNT(*), 0)",
            "filtro": "tem_dado_omdb = 1",
            "unidade": "proporção (0–1)",
            "kpi": True,
            "objetivo": "Priorizar na curadoria títulos com maior potencial de indicação ao Oscar.",
        },
        "orcamento_mediano": {
            "fato": "filmes",
            "formula": "MEDIAN(orcamento)",
            "filtro": "orcamento IS NOT NULL",
            "unidade": "US$",
            "kpi": False,
        },
        "nota_imdb_media": {
            "fato": "filmes",
            "formula": "AVG(nota_imdb)",
            "unidade": "nota (0–10)",
            "kpi": False,
        },
        "metascore_medio": {
            "fato": "filmes",
            "formula": "AVG(metascore)",
            "unidade": "nota (0–100)",
            "kpi": False,
        },
        # ---- fato filme_genero (nomes próprios: a granularidade é outra) --
        "n_base_oscar_genero": {
            "fato": "filme_genero",
            "formula": "COUNT(*)",
            "filtro": "tem_dado_omdb = 1",
            "unidade": "pares filme-gênero",
            "kpi": False,
        },
        "taxa_oscar_indicacao_genero": {
            "fato": "filme_genero",
            "formula": "SUM(CAST(teve_oscar_indicacao AS DOUBLE)) / NULLIF(COUNT(*), 0)",
            "filtro": "tem_dado_omdb = 1",
            "unidade": "proporção (0–1)",
            "kpi": False,
        },
        # ---- fato agregada: razão das somas, nunca média das taxas ---------
        "taxa_oscar_indicacao_agregada": {
            "fato": "oscar_genero_decada",
            "formula": "SUM(CAST(n_oscar_indicacao AS DOUBLE)) / NULLIF(SUM(n_filmes), 0)",
            "unidade": "proporção (0–1)",
            "kpi": False,
        },
        "nota_imdb_media_agregada": {
            "fato": "oscar_genero_decada",
            "formula": "SUM(CAST(soma_nota_imdb AS DOUBLE)) / NULLIF(SUM(n_com_nota_imdb), 0)",
            "unidade": "nota (0–10)",
            "kpi": False,
        },
    },
}


def consulta(metricas, agrupamento=(), recorte="TRUE"):
    """Executa o SQL de uma ou mais métricas do catálogo.

    - Cada métrica é calculada na sua fato (view); os resultados são unidos
      explicitamente pelas colunas do agrupamento (sem NATURAL JOIN).
    - Valida métricas e dimensões permitidas com ValueError.
    - Sem agrupamento e com uma métrica, devolve o escalar; senão, um DataFrame.
    """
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
        m = CATALOGO["metricas"][nome]
        dimensoes = CATALOGO["fatos"][m["fato"]]["dimensoes"]
        invalidas = sorted(set(agrupamento) - set(dimensoes))
        if invalidas:
            raise ValueError(
                f"{nome} (fato '{m['fato']}', granularidade "
                f"'{CATALOGO['fatos'][m['fato']]['granularidade']}') "
                f"não se agrupa por {invalidas}."
            )
        colunas = ", ".join([*agrupamento, f"{m['formula']} AS {nome}"])
        filtro = m.get("filtro", "TRUE")
        partes.append(
            f"(SELECT {colunas} FROM {m['fato']} "
            f"WHERE ({filtro}) AND ({recorte}) GROUP BY ALL)"
        )

    if len(partes) == 1:
        sql = f"SELECT * FROM {partes[0]} AS p0"
    elif not agrupamento:
        sql = "SELECT * FROM " + " CROSS JOIN ".join(
            f"{p} AS p{i}" for i, p in enumerate(partes)
        )
    else:
        select_cols = [*[f"COALESCE(" + ", ".join(f"p{i}.{c}" for i in range(len(partes))) + f") AS {c}" for c in agrupamento]]
        select_cols.extend(f"p{i}.{m}" for i, m in enumerate(metricas))
        from_clause = f"{partes[0]} AS p0"
        for i in range(1, len(partes)):
            on_cond = " AND ".join(
                f"p0.{c} IS NOT DISTINCT FROM p{i}.{c}" for c in agrupamento
            )
            from_clause += f" FULL OUTER JOIN {partes[i]} AS p{i} ON {on_cond}"
        sql = f"SELECT {', '.join(select_cols)} FROM {from_clause}"

    order_clause = " ORDER BY ALL" if agrupamento else ""
    res = con.sql(sql + order_clause).df()

    if agrupamento or len(metricas) > 1:
        return res
    return res[metricas[0]].item()


# ---------------------------------------------------------------------------
# CONFERÊNCIAS: cada métrica é comparada com um número em que a equipe confia,
# lido direto da fato (sem passar pelas views do catálogo).
# ---------------------------------------------------------------------------
def conferir(verbose=True):
    con = _get_connection()
    log = print if verbose else (lambda *a, **k: None)
    t = {n: f"'{(GOLD / (n + '.parquet')).as_posix()}'" for n in TABELAS_GOLD}

    # 1) as junções das views não perdem nem repetem filmes
    total_fato = con.sql(f"SELECT COUNT(*) FROM {t['fato_filme']}").fetchall()[0][0]
    guardados = con.sql(
        f"""SELECT COUNT(*) FROM {t['fato_filme']} f
            JOIN {t['dim_data']} d ON f.data_lancamento = d.data
            WHERE d.parte_guardada"""
    ).fetchall()[0][0]
    na_view = consulta("num_filmes")
    log(f"[1] fato_filme={total_fato}  guardados={guardados}  view filmes={na_view}")
    if na_view + guardados != total_fato:
        raise RuntimeError(
            "A view 'filmes' perdeu ou repetiu filmes (data_lancamento sem linha em "
            "dim_data? perfil_sk/origem_sk órfão?)."
        )

    # 2) n_oscar_indicacao e denominador batem com a fato lida direto
    n_dir, base_dir = con.sql(
        f"""SELECT SUM(CAST(f.teve_oscar_indicacao AS DOUBLE)), COUNT(*)
            FROM {t['fato_filme']} f
            JOIN {t['dim_data']} d ON f.data_lancamento = d.data
            WHERE NOT d.parte_guardada AND f.tem_dado_omdb = 1"""
    ).fetchall()[0]
    n_cat = consulta("n_oscar_indicacao")
    b_cat = consulta("n_base_oscar")
    log(f"[2] n_oscar_indicacao catálogo={n_cat}  direto={n_dir} | base {b_cat} / {base_dir}")
    if n_cat != n_dir or b_cat != base_dir:
        raise RuntimeError("Divergência entre catálogo e fato_filme em n_oscar_indicacao/n_base_oscar.")

    # 3) a razão se confere pelas partes: taxa × base refaz n_oscar_indicacao
    taxa = consulta("taxa_oscar_indicacao")
    log(f"[3] taxa_oscar_indicacao={taxa:.4f}  taxa×base={taxa * base_dir:.2f}  n_oscar_indicacao={n_dir}")
    if abs(taxa * base_dir - n_dir) >= 1e-6:
        raise RuntimeError("A taxa_oscar_indicacao não recompõe n_oscar_indicacao.")

    # 4) a taxa por grupos refaz a taxa geral (razão das somas, não média das taxas)
    por_origem = consulta(["n_oscar_indicacao", "n_base_oscar"], ["origem_coleta"])
    refeita = por_origem["n_oscar_indicacao"].sum() / por_origem["n_base_oscar"].sum()
    log(f"[4] taxa refeita pelas origens={refeita:.4f}")
    if abs(refeita - taxa) >= 1e-9:
        raise RuntimeError("A taxa refeita por origem_coleta diverge da taxa geral.")

    # 5) filme_genero: uma linha por par filme-gênero (cada filme aparece N vezes)
    pares = con.sql(
        f"""SELECT COUNT(*) FROM {t['ponte_filme_genero']} b
            WHERE b.tmdb_id IN (SELECT tmdb_id FROM filmes)"""
    ).fetchall()[0][0]
    na_fg = con.sql("SELECT COUNT(*) FROM filme_genero").fetchall()[0][0]
    log(f"[5] pares filme-gênero na ponte={pares}  view filme_genero={na_fg}")
    if pares != na_fg:
        raise RuntimeError("A junção com dim_genero perdeu pares (genero_sk órfão?).")

    # 6) fato agregada x fato atômica: todas as colunas, por (década, gênero).
    atomico = con.sql(
        """SELECT decada, genero_sk, COUNT(*) AS n_filmes,
                  COALESCE(SUM(teve_oscar_indicacao), 0) AS n_oscar_indicacao,
                  COALESCE(SUM(teve_oscar_vitoria), 0)   AS n_oscar_vitoria,
                  COUNT(orcamento) AS n_com_orcamento, COALESCE(SUM(orcamento), 0) AS soma_orcamento,
                  COUNT(nota_imdb) AS n_com_nota_imdb, COALESCE(SUM(nota_imdb), 0) AS soma_nota_imdb,
                  COUNT(metascore) AS n_com_metascore, COALESCE(SUM(metascore), 0) AS soma_metascore
           FROM filme_genero WHERE tem_dado_omdb = 1 GROUP BY ALL"""
    ).df()
    agreg = con.sql(f"SELECT * FROM {t['fato_oscar_genero_decada']}").df()
    chaves = ["decada", "genero_sk"]
    cmp = atomico.merge(agreg, on=chaves, how="outer", suffixes=("_at", "_ag")).fillna(0)
    cols = [c for c in agreg.columns if c not in chaves]
    dif = {c: (cmp[c + "_at"] - cmp[c + "_ag"]).abs().max() for c in cols}
    log("[6] maior diferença agregada x atômica por coluna:", {k: round(float(v), 4) for k, v in dif.items()})
    if not all(v < 0.01 for v in dif.values()):
        raise RuntimeError(
            "A fato agregada não bate com a atômica. Verifique se a agregada foi "
            "montada com WHERE NOT parte_guardada e tem_dado_omdb = 1."
        )
    log("conferências OK")


def imprimir_catalogo():
    print("FATOS")
    for n, f in CATALOGO["fatos"].items():
        print(f"  {n:22s} {f['granularidade']:26s} dims: {', '.join(f['dimensoes'])}")
    print("\nMÉTRICAS")
    for n, m in CATALOGO["metricas"].items():
        kpi = "KPI" if m["kpi"] else "   "
        print(
            f"  {kpi} {n:30s} {m['fato']:20s} {m['unidade']:18s} "
            f"{m['formula']:55s} filtro: {m.get('filtro', '-')}"
        )


if __name__ == "__main__":
    imprimir_catalogo()
    print()
    conferir()
