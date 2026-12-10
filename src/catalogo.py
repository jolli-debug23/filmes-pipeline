"""Catálogo de métricas do projeto de filmes (desafio da Aula 11, KPIs Parte A).

Regra do jogo: toda métrica é definida UMA vez aqui (fórmula + filtro da
definição) e calculada pela função consulta(), lendo só de data/gold/.
Nenhuma linha é corrigida neste arquivo: aqui só se junta, agrega e divide.

Rodar da raiz do projeto:  uv run python src/catalogo.py
"""
from pathlib import Path

import duckdb

GOLD = Path("data/gold")
T = {n: f"'{(GOLD / (n + '.parquet')).as_posix()}'" for n in [
    "fato_filme", "dim_data", "dim_genero", "dim_origem", "dim_perfil",
    "ponte_filme_genero", "fato_oscar_genero_decada"]}

con = duckdb.connect()

# ---------------------------------------------------------------------------
# VIEWS: uma por fato, com as dimensões já ao lado (toda junção é muitos-para-um,
# exceto a ponte de gêneros, que está isolada na view filme_genero).
# ---------------------------------------------------------------------------

# Granularidade: um filme. A parte guardada (dim_data.parte_guardada) fica de
# fora: ela só pode ser usada na Etapa 3, para confirmar ou derrubar hipóteses.
con.sql(f"""
CREATE VIEW filmes AS
SELECT f.tmdb_id, d.ano, d.decada,
       p.tem_franquia, p.origem_coleta, p.status,
       o.pais_producao, o.idioma_original,
       f.orcamento, f.receita, f.nota_imdb, f.metascore,
       f.teve_oscar_indicacao, f.teve_oscar_vitoria, f.tem_dado_omdb,
       -- faixa de orçamento: quartis entre os filmes COM orçamento (sem parte guardada)
       CASE WHEN f.orcamento IS NULL THEN NULL
            ELSE 'Q' || CAST(NTILE(4) OVER (PARTITION BY (f.orcamento IS NULL)
                                            ORDER BY f.orcamento) AS VARCHAR)
       END AS faixa_orcamento,
       -- faixas de nota: as mesmas da exploração (P3)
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
FROM {T['fato_filme']} f
JOIN {T['dim_data']} d ON f.data_lancamento = d.data
JOIN {T['dim_perfil']} p USING (perfil_sk)
JOIN {T['dim_origem']} o USING (origem_sk)
WHERE NOT d.parte_guardada
""")

# Granularidade: um filme EM UM gênero. Um filme com 3 gêneros aparece 3 vezes.
# Por isso as métricas desta view têm nome próprio (sufixo _genero).
con.sql(f"""
CREATE VIEW filme_genero AS
SELECT fl.*, g.genero_sk, g.genero_nome, g.grupo_genero
FROM filmes fl
JOIN {T['ponte_filme_genero']} b USING (tmdb_id)
JOIN {T['dim_genero']} g USING (genero_sk)
""")

# Granularidade: um gênero em uma década (fato agregada, já pré-somada).
con.sql(f"""
CREATE VIEW oscar_genero_decada AS
SELECT a.*, g.genero_nome, g.grupo_genero
FROM {T['fato_oscar_genero_decada']} a
JOIN {T['dim_genero']} g USING (genero_sk)
""")

# ---------------------------------------------------------------------------
# CATÁLOGO
# ---------------------------------------------------------------------------
_DIM_FILME = ["ano", "decada", "tem_franquia", "origem_coleta", "status",
              "pais_producao", "idioma_original", "faixa_orcamento",
              "faixa_metascore", "faixa_imdb", "teve_oscar_indicacao", "tem_dado_omdb"]

CATALOGO = {
    "fatos": {
        "filmes": {"granularidade": "um filme", "dimensoes": _DIM_FILME},
        "filme_genero": {"granularidade": "um filme em um gênero",
                         "dimensoes": _DIM_FILME + ["genero_nome", "grupo_genero"]},
        "oscar_genero_decada": {"granularidade": "um gênero em uma década",
                                "dimensoes": ["decada", "genero_nome", "grupo_genero"]},
    },
    "metricas": {
        # ---- fato filmes -------------------------------------------------
        "num_filmes": {"fato": "filmes", "formula": "COUNT(*)", "kpi": False},
        # denominador da taxa: só filmes com registro no OMDB (sem ele, não há
        # como saber se o filme teve Oscar). É o "filtro da definição".
        "n_base_oscar": {"fato": "filmes", "formula": "COUNT(*)",
                         "filtro": "tem_dado_omdb = 1", "kpi": False},
        "n_oscar_indicacao": {"fato": "filmes", "formula": "SUM(teve_oscar_indicacao)",
                    "filtro": "tem_dado_omdb = 1", "kpi": False},
        "taxa_oscar_indicacao": {"fato": "filmes", "formula": "SUM(teve_oscar_indicacao) / COUNT(*)",
                       "filtro": "tem_dado_omdb = 1", "kpi": True},
        "orcamento_mediano": {"fato": "filmes", "formula": "MEDIAN(orcamento)",
                              "filtro": "orcamento IS NOT NULL", "kpi": False},
        "nota_imdb_media": {"fato": "filmes", "formula": "AVG(nota_imdb)", "kpi": False},
        "metascore_medio": {"fato": "filmes", "formula": "AVG(metascore)", "kpi": False},
        # ---- fato filme_genero (nomes próprios: a granularidade é outra) --
        "n_base_oscar_genero": {"fato": "filme_genero", "formula": "COUNT(*)",
                                "filtro": "tem_dado_omdb = 1", "kpi": False},
        "taxa_oscar_indicacao_genero": {"fato": "filme_genero",
                              "formula": "SUM(teve_oscar_indicacao) / COUNT(*)",
                              "filtro": "tem_dado_omdb = 1", "kpi": False},
        # ---- fato agregada: razão das somas, nunca média das taxas ---------
        "taxa_oscar_indicacao_agregada": {"fato": "oscar_genero_decada",
                                "formula": "SUM(n_oscar_indicacao) / SUM(n_filmes)", "kpi": False},
        "nota_imdb_media_agregada": {"fato": "oscar_genero_decada",
                                     "formula": "SUM(soma_nota_imdb) / SUM(n_com_nota_imdb)",
                                     "kpi": False},
    },
}


def consulta(metricas, agrupamento=(), recorte="TRUE"):
    """Escreve e executa o SQL de uma ou mais métricas do catálogo.

    - Cada métrica é calculada na SUA fato (view); só os resultados se juntam.
    - O assert barra agrupamentos que a fato não alcança.
    - Sem agrupamento e com uma métrica, devolve o número; senão, um DataFrame.
    - Cuidado: a junção é pelas colunas do agrupamento; grupos com valor NULL
      não se juntam. Use recorte (ex.: "faixa_orcamento IS NOT NULL") se precisar.
    """
    if isinstance(metricas, str):
        metricas = [metricas]
    partes = []
    for nome in metricas:
        m = CATALOGO["metricas"][nome]
        dimensoes = CATALOGO["fatos"][m["fato"]]["dimensoes"]
        assert set(agrupamento) <= set(dimensoes), (
            f"{nome} (fato {m['fato']}, granularidade "
            f"'{CATALOGO['fatos'][m['fato']]['granularidade']}') "
            f"não se agrupa por {list(agrupamento)}")
        colunas = ", ".join([*agrupamento, f"{m['formula']} AS {nome}"])
        partes.append(f"""(SELECT {colunas} FROM {m['fato']}
                           WHERE {m.get('filtro', 'TRUE')} AND {recorte} GROUP BY ALL)""")
    juncao = " NATURAL JOIN " if agrupamento else " CROSS JOIN "
    res = con.sql("SELECT * FROM " + juncao.join(partes) + " ORDER BY ALL").df()
    if agrupamento or len(metricas) > 1:
        return res
    return res[metricas[0]].item()


# ---------------------------------------------------------------------------
# CONFERÊNCIAS: cada métrica é comparada com um número em que a equipe confia,
# lido direto da fato (sem passar pelas views do catálogo).
# ---------------------------------------------------------------------------
def conferir(verbose=True):
    log = print if verbose else (lambda *a, **k: None)

    # 1) as junções das views não perdem nem repetem filmes
    total_fato = con.sql(f"SELECT COUNT(*) FROM {T['fato_filme']}").fetchall()[0][0]
    guardados = con.sql(f"""SELECT COUNT(*) FROM {T['fato_filme']} f
        JOIN {T['dim_data']} d ON f.data_lancamento = d.data WHERE d.parte_guardada""").fetchall()[0][0]
    na_view = consulta("num_filmes")
    log(f"[1] fato_filme={total_fato}  guardados={guardados}  view filmes={na_view}")
    assert na_view + guardados == total_fato, (
        "a view filmes perdeu ou repetiu filmes (data_lancamento sem linha em "
        "dim_data? perfil_sk/origem_sk órfão?)")

    # 2) n_oscar_indicacao e denominador batem com a fato lida direto
    n_dir, base_dir = con.sql(f"""SELECT SUM(f.teve_oscar_indicacao), COUNT(*) FROM {T['fato_filme']} f
        JOIN {T['dim_data']} d ON f.data_lancamento = d.data
        WHERE NOT d.parte_guardada AND f.tem_dado_omdb = 1""").fetchall()[0]
    log(f"[2] n_oscar_indicacao catálogo={consulta('n_oscar_indicacao')}  direto={n_dir} | base {consulta('n_base_oscar')} / {base_dir}")
    assert consulta("n_oscar_indicacao") == n_dir and consulta("n_base_oscar") == base_dir

    # 3) a razão se confere pelas partes: taxa × base refaz n_oscar_indicacao
    taxa = consulta("taxa_oscar_indicacao")
    log(f"[3] taxa_oscar_indicacao={taxa:.4f}  taxa×base={taxa * base_dir:.2f}  n_oscar_indicacao={n_dir}")
    assert abs(taxa * base_dir - n_dir) < 1e-6

    # 4) a taxa por grupos refaz a taxa geral (razão das somas, não média das taxas)
    por_origem = consulta(["n_oscar_indicacao", "n_base_oscar"], ["origem_coleta"])
    refeita = por_origem.n_oscar_indicacao.sum() / por_origem.n_base_oscar.sum()
    log(f"[4] taxa refeita pelas origens={refeita:.4f}")
    assert abs(refeita - taxa) < 1e-9

    # 5) filme_genero: uma linha por par filme-gênero (cada filme aparece N vezes)
    pares = con.sql(f"""SELECT COUNT(*) FROM {T['ponte_filme_genero']} b
        WHERE b.tmdb_id IN (SELECT tmdb_id FROM filmes)""").fetchall()[0][0]
    na_fg = con.sql("SELECT COUNT(*) FROM filme_genero").fetchall()[0][0]
    log(f"[5] pares filme-gênero na ponte={pares}  view filme_genero={na_fg}")
    assert pares == na_fg, "a junção com dim_genero perdeu pares (genero_sk órfão?)"

    # 6) fato agregada x fato atômica: todas as colunas, por (década, gênero).
    #    Regra de montagem da agregada: sem a parte guardada e só com tem_dado_omdb = 1
    #    (assim n_filmes da agregada = n_base_oscar_genero).
    atomico = con.sql("""
        SELECT decada, genero_sk, COUNT(*) AS n_filmes,
               COALESCE(SUM(teve_oscar_indicacao), 0)          AS n_oscar_indicacao,
               COALESCE(SUM(teve_oscar_vitoria), 0)  AS n_oscar_vitoria,
               COUNT(orcamento)  AS n_com_orcamento,  COALESCE(SUM(orcamento), 0)  AS soma_orcamento,
               COUNT(nota_imdb)  AS n_com_nota_imdb,  COALESCE(SUM(nota_imdb), 0)  AS soma_nota_imdb,
               COUNT(metascore)  AS n_com_metascore,  COALESCE(SUM(metascore), 0)  AS soma_metascore
        FROM filme_genero WHERE tem_dado_omdb = 1 GROUP BY ALL""").df()
    agreg = con.sql(f"SELECT * FROM {T['fato_oscar_genero_decada']}").df()
    chaves = ["decada", "genero_sk"]
    cmp = atomico.merge(agreg, on=chaves, how="outer", suffixes=("_at", "_ag")).fillna(0)
    cols = [c for c in agreg.columns if c not in chaves]
    dif = {c: (cmp[c + "_at"] - cmp[c + "_ag"]).abs().max() for c in cols}
    log("[6] maior diferença agregada x atômica por coluna:", {k: round(v, 4) for k, v in dif.items()})
    assert all(v < 0.01 for v in dif.values()), (
        "a fato agregada não bate com a atômica. Causas prováveis: a agregada foi "
        "montada COM a parte guardada (corrigir no model.py: WHERE NOT parte_guardada) "
        "ou sem o filtro tem_dado_omdb = 1. Rode src/checar_agregada.py para ver qual.")
    log("conferências OK")


def imprimir_catalogo():
    print("FATOS")
    for n, f in CATALOGO["fatos"].items():
        print(f"  {n:22s} {f['granularidade']:26s} dims: {', '.join(f['dimensoes'])}")
    print("\nMÉTRICAS")
    for n, m in CATALOGO["metricas"].items():
        kpi = "KPI" if m["kpi"] else "   "
        print(f"  {kpi} {n:26s} {m['fato']:20s} {m['formula']:45s} filtro: {m.get('filtro', '-')}")


if __name__ == "__main__":
    imprimir_catalogo()
    print()
    conferir()
