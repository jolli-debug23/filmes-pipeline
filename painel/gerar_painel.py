"""Gera painel/painel.html (autônomo) a partir de data/gold/*.parquet.

Uso:  uv run python src/gerar_painel.py [--gold data/gold] [--saida painel/painel.html]
"""
import argparse, json
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("--gold", default=ROOT / "data" / "gold")
ap.add_argument("--trusted", default=ROOT / "data" / "trusted" / "filmes.parquet")
ap.add_argument("--saida", default=ROOT / "painel" / "painel.html")
a = ap.parse_args()
g = Path(a.gold).as_posix()

con = duckdb.connect()
generos = [r[0] for r in con.execute(f"SELECT genero_nome FROM '{g}/dim_genero.parquet' ORDER BY genero_sk").fetchall()]
sk = {r[0]: i for i, r in enumerate(con.execute(f"SELECT genero_sk FROM '{g}/dim_genero.parquet' ORDER BY genero_sk").fetchall())}
mask = {}
for t, s in con.execute(f"SELECT tmdb_id, genero_sk FROM '{g}/ponte_filme_genero.parquet'").fetchall():
    mask[t] = mask.get(t, 0) | (1 << sk[s])

rows = con.execute(f"""
  SELECT f.tmdb_id, t.titulo, YEAR(f.data_lancamento), p.origem_coleta, p.tem_franquia,
         CASE WHEN f.tem_dado_omdb = 1 THEN f.teve_oscar_indicacao END, f.metascore, f.nota_imdb,
         f.orcamento / 1e6, d.parte_guardada
  FROM '{g}/fato_filme.parquet' f
  JOIN '{g}/dim_perfil.parquet' p USING (perfil_sk)
  JOIN '{g}/dim_data.parquet' d ON d.data = f.data_lancamento
  JOIN '{Path(a.trusted).as_posix()}' t USING (tmdb_id)
  ORDER BY f.tmdb_id""").fetchall()

def n(v): return None if v is None else round(float(v), 2)
filmes = [[r[0], r[1], r[2], 0 if r[3] == "legado_popularidade" else 1, int(r[4]),
           None if r[5] is None else int(r[5]), n(r[6]), n(r[7]), n(r[8]),
           mask.get(r[0], 0), int(r[9])] for r in rows]

html = (Path(__file__).with_name("painel_modelo.html")).read_text(encoding="utf-8")
html = html.replace("__DADOS__", json.dumps({"generos": generos, "filmes": filmes}, ensure_ascii=False, separators=(",", ":")))
saida = Path(a.saida); saida.parent.mkdir(parents=True, exist_ok=True)
saida.write_text(html, encoding="utf-8")
print(f"{len(filmes)} filmes -> {saida}")
