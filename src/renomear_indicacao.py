"""Renomeia teve_oscar -> teve_oscar_indicacao (e as métricas que dependem dele).

Motivo (retorno do professor, Etapa 2): a coluna é verdadeira quando o filme foi
INDICADO ao Oscar, tenha vencido ou não; o nome antigo sugeria que ele ganhou.
O par certo é teve_oscar_indicacao / teve_oscar_vitoria.

Como usar (da raiz do projeto):
  1) git add -A && git commit -m "antes de renomear"     # o git é o seu desfazer
  2) uv run python src/renomear_indicacao.py             # só MOSTRA o que mudaria
  3) uv run python src/renomear_indicacao.py --aplicar   # aplica
  4) refazer tudo: transform, exploracao, model, catalogo, graficos

Troca só nomes inteiros: teve_oscar_vitoria e n_oscar_vitoria NÃO são tocados.
Não mexe em data/, .venv/, .git/, .quarto/, *.html nem *.pdf (arquivos gerados).
Os textos em português ("Oscar" -> "indicação ao Oscar") ficam por sua conta.
"""
import re
import sys
from pathlib import Path

MAPA = [  # nome antigo -> nome novo (nomes inteiros)
    ("teve_oscar", "teve_oscar_indicacao"),
    ("n_oscar", "n_oscar_indicacao"),
    ("taxa_oscar_genero", "taxa_oscar_indicacao_genero"),
    ("taxa_oscar_agregada", "taxa_oscar_indicacao_agregada"),
    ("taxa_oscar", "taxa_oscar_indicacao"),
]
EXTENSOES = {".py", ".qmd", ".md", ".yml", ".toml"}
IGNORAR = {".git", ".venv", ".quarto", "data", "node_modules", "__pycache__", "logs", "state"}
BORDA = r"(?<![A-Za-z0-9_]){}(?![A-Za-z0-9_])"


def arquivos(raiz: Path):
    for p in raiz.rglob("*"):
        if p.is_file() and p.suffix in EXTENSOES and not (set(p.relative_to(raiz).parts) & IGNORAR) \
                and not any(part.endswith("_files") for part in p.parts) and p.name != Path(__file__).name:
            yield p


def main():
    aplicar = "--aplicar" in sys.argv
    total = 0
    for p in sorted(arquivos(Path("."))):
        try:
            with open(p, encoding="utf-8", newline="") as fh:
                texto = fh.read()
        except UnicodeDecodeError:
            continue
        novo, achados = texto, {}
        for antigo, nome_novo in MAPA:
            novo, n = re.subn(BORDA.format(re.escape(antigo)), nome_novo, novo)
            if n:
                achados[antigo] = n
        if achados:
            total += sum(achados.values())
            print(f"{p.as_posix():45s} " + ", ".join(f"{k}: {v}" for k, v in achados.items()))
            if aplicar:
                with open(p, "w", encoding="utf-8", newline="") as fh:
                    fh.write(novo)
    print(f"\n{total} ocorrência(s) {'trocadas' if aplicar else 'a trocar (nada foi alterado; use --aplicar)'}.")


if __name__ == "__main__":
    main()
