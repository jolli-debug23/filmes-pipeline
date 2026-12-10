"""Descobre de qual universo de filmes a fato_oscar_genero_decada foi montada.

Compara a agregada com a fato atômica (fato_filme + ponte) sob 4 hipóteses e
mostra, para cada uma, a maior diferença por coluna e as décadas onde diverge.

Rodar da raiz:  uv run python src/checar_agregada.py
"""
from pathlib import Path

import duckdb

G = Path("data/gold")
p = lambda n: f"'{(G / (n + '.parquet')).as_posix()}'"
con = duckdb.connect()

COLUNAS = ["n_filmes", "n_oscar_indicacao", "n_oscar_vitoria", "n_com_orcamento", "soma_orcamento",
           "n_com_nota_imdb", "soma_nota_imdb", "n_com_metascore", "soma_metascore"]

HIPOTESES = {
    "A) todos os filmes (COM parte guardada)": "TRUE",
    "B) sem a parte guardada": "NOT d.parte_guardada",
    "C) todos, só com tem_dado_omdb = 1": "f.tem_dado_omdb = 1",
    "D) sem parte guardada e só com tem_dado_omdb = 1": "NOT d.parte_guardada AND f.tem_dado_omdb = 1",
}


def atomico(filtro):
    return con.sql(f"""
        SELECT d.decada, b.genero_sk, COUNT(*) AS n_filmes,
               COALESCE(SUM(f.teve_oscar_indicacao), 0)         AS n_oscar_indicacao,
               COALESCE(SUM(f.teve_oscar_vitoria), 0) AS n_oscar_vitoria,
               COUNT(f.orcamento) AS n_com_orcamento, COALESCE(SUM(f.orcamento), 0) AS soma_orcamento,
               COUNT(f.nota_imdb) AS n_com_nota_imdb, COALESCE(SUM(f.nota_imdb), 0) AS soma_nota_imdb,
               COUNT(f.metascore) AS n_com_metascore, COALESCE(SUM(f.metascore), 0) AS soma_metascore
        FROM {p('fato_filme')} f
        JOIN {p('dim_data')} d ON f.data_lancamento = d.data
        JOIN {p('ponte_filme_genero')} b USING (tmdb_id)
        WHERE {filtro}
        GROUP BY ALL""").df()


agreg = con.sql(f"SELECT * FROM {p('fato_oscar_genero_decada')}").df()
print(f"agregada: {len(agreg)} linhas, soma de n_filmes = {agreg.n_filmes.sum()}\n")

melhor = None
for nome, filtro in HIPOTESES.items():
    at = atomico(filtro)
    m = at.merge(agreg, on=["decada", "genero_sk"], how="outer", suffixes=("_at", "_ag")).fillna(0)
    dif = {c: float((m[c + "_at"] - m[c + "_ag"]).abs().max()) for c in COLUNAS}
    pior = max(dif.values())
    print(f"{nome}\n   maior diferença: {pior:.2f}  (n_filmes: {dif['n_filmes']:.0f}, n_oscar_indicacao: {dif['n_oscar_indicacao']:.0f})")
    if pior > 0.01:
        por_decada = (m.assign(d=(m.n_filmes_at - m.n_filmes_ag).abs()).groupby("decada").d.sum())
        print("   diverge em:", {int(k): int(v) for k, v in por_decada[por_decada > 0].items()})
    if melhor is None or pior < melhor[1]:
        melhor = (nome, pior)

print("\nMelhor ajuste:", melhor[0], "(diferença", round(melhor[1], 4), ")")
if melhor[1] > 0.01:
    print("Nenhuma hipótese bate: a agregada usa outra regra de montagem. Mande esta saída.")
