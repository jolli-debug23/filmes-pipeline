"""Gráficos da apresentação. Todo número vem de consulta() (catálogo), nunca de
uma conta nova: assim o gráfico mostra exatamente a métrica definida.

Rodar da raiz do projeto:  uv run python src/graficos.py
Saída: docs/figures/metricas_*.png
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from catalogo import conferir, consulta

SAIDA = Path("docs/figures")
SAIDA.mkdir(parents=True, exist_ok=True)
N_MIN = 20          # grupos com menos filmes que isto não viram barra (muito ruído)
AZUL, CINZA, LARANJA = "#2563eb", "#94a3b8", "#d97706"

plt.rcParams.update({"font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.dpi": 150})


def pct(x):
    return f"{x * 100:.1f}%"


def salvar(fig, nome):
    caminho = SAIDA / f"metricas_{nome}.png"
    fig.savefig(caminho, bbox_inches="tight")
    plt.close(fig)
    print("gerado:", caminho)


# 1) KPI: um cartão com o número da gestão ----------------------------------
def fig_kpi():
    taxa = consulta("taxa_oscar")
    n_oscar, base = consulta("n_oscar"), consulta("n_base_oscar")
    fig, ax = plt.subplots(figsize=(5, 2.4))
    ax.axis("off")
    ax.text(0.02, 0.80, "taxa_oscar (KPI)", fontsize=12, color="#475569", transform=ax.transAxes)
    ax.text(0.02, 0.30, pct(taxa), fontsize=44, weight="bold", color=AZUL, transform=ax.transAxes)
    ax.text(0.02, 0.02, f"{int(n_oscar)} filmes com Oscar em {int(base)} com dado do OMDB\n"
            "(parte guardada fora)", fontsize=9, color="#475569", transform=ax.transAxes)
    salvar(fig, "kpi")


# 2) P1: gênero --------------------------------------------------------------
def fig_genero():
    df = consulta(["taxa_oscar_genero", "n_base_oscar_genero"], ["genero_nome"])
    df = df[df.n_base_oscar_genero >= N_MIN].sort_values("taxa_oscar_genero")
    fig, ax = plt.subplots(figsize=(7, 0.42 * len(df) + 1.6))
    barras = ax.barh(df.genero_nome, df.taxa_oscar_genero, color=CINZA)
    barras[-1].set_color(AZUL)
    for b, (_, r) in zip(barras, df.iterrows()):
        ax.text(b.get_width() + 0.005, b.get_y() + b.get_height() / 2,
                f"{pct(r.taxa_oscar_genero)}  (n={int(r.n_base_oscar_genero)})", va="center", fontsize=9)
    ax.set_xlim(0, df.taxa_oscar_genero.max() * 1.3)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v * 100:.0f}%")
    topo, base = df.iloc[-1], df.iloc[0]
    ax.set_title(f"{topo.genero_nome} lidera ({pct(topo.taxa_oscar_genero)}); "
                 f"{base.genero_nome} fica por último ({pct(base.taxa_oscar_genero)})", loc="left", fontsize=11)
    ax.set_xlabel(f"Filmes com Oscar (gêneros com n ≥ {N_MIN}; um filme conta em cada gênero dele)")
    salvar(fig, "genero")


# 3) P2: orçamento (e franquia) ------------------------------------------------
def fig_orcamento():
    df = consulta(["taxa_oscar", "n_base_oscar"], ["faixa_orcamento", "tem_franquia"],
                  recorte="faixa_orcamento IS NOT NULL")
    faixas = sorted(df.faixa_orcamento.unique())
    fig, ax = plt.subplots(figsize=(7, 4))
    larg = 0.38
    for i, (fr, cor, rot) in enumerate([(False, CINZA, "fora de franquia"), (True, AZUL, "franquia")]):
        sub = df[df.tem_franquia == fr].set_index("faixa_orcamento").reindex(faixas)
        xs = [k + (i - 0.5) * larg for k in range(len(faixas))]
        ax.bar(xs, sub.taxa_oscar.fillna(0), larg, color=cor, label=rot)
        for x, (_, r) in zip(xs, sub.iterrows()):
            if r.taxa_oscar == r.taxa_oscar:  # não é NaN
                ax.text(x, r.taxa_oscar + 0.01, f"{r.taxa_oscar * 100:.0f}%\nn={int(r.n_base_oscar)}",
                        ha="center", fontsize=8)
    ax.set_xticks(range(len(faixas)))
    ax.set_xticklabels([f"{f}\n" + ("menor orçamento" if f == faixas[0] else "maior orçamento" if f == faixas[-1] else "")
                        for f in faixas])
    ax.yaxis.set_major_formatter(lambda v, _: f"{v * 100:.0f}%")
    ax.set_ylim(0, df.taxa_oscar.max() * 1.3)
    ax.set_title("Quanto maior o orçamento, maior a taxa de Oscar", loc="left", fontsize=11)
    ax.set_ylabel("Filmes com Oscar")
    ax.legend(frameon=False)
    salvar(fig, "orcamento")


# 4) P3: notas (Metascore e IMDb, filmes com x sem Oscar) -------------------------
def fig_notas():
    df = consulta(["nota_imdb_media", "metascore_medio"], ["teve_oscar"], recorte="tem_dado_omdb = 1")
    df = df.set_index("teve_oscar")
    fig, axs = plt.subplots(1, 2, figsize=(7, 3.6), sharey=True)
    for ax, col, tit in zip(axs, ["metascore_medio", "nota_imdb_media"], ["Metascore", "Nota IMDb"]):
        valores = [df.loc[0, col], df.loc[1, col]]
        ax.bar(["sem Oscar", "com Oscar"], valores, color=[CINZA, AZUL], width=0.55)
        for x, v in enumerate(valores):
            ax.text(x, v + 0.8, f"{v:.1f}", ha="center")
        ax.set_title(f"{tit}: +{valores[1] - valores[0]:.1f} pontos", fontsize=11)
    axs[0].set_ylim(0, max(df.metascore_medio.max(), df.nota_imdb_media.max()) * 1.15)
    axs[0].set_ylabel("Média da nota")
    fig.suptitle("Metascore e IMDb separam filmes com e sem Oscar", x=0.01, ha="left", fontsize=11)
    salvar(fig, "notas")


# 5) Controle: origem da coleta (viés de seleção) ---------------------------------
def fig_controle():
    df = consulta(["taxa_oscar", "n_base_oscar"], ["origem_coleta", "decada"])
    df = df[df.n_base_oscar >= 10]
    geral = consulta(["taxa_oscar", "n_base_oscar"], ["origem_coleta"]).set_index("origem_coleta")
    origens = list(geral.sort_values("taxa_oscar", ascending=False).index)
    decadas = sorted(df.decada.unique())
    fig, ax = plt.subplots(figsize=(8, 4))
    larg = 0.8 / len(origens)
    for i, (o, cor) in enumerate(zip(origens, [AZUL, CINZA, LARANJA, "#475569"])):
        sub = df[df.origem_coleta == o].set_index("decada").reindex(decadas)
        xs = [k + (i - (len(origens) - 1) / 2) * larg for k in range(len(decadas))]
        ax.bar(xs, sub.taxa_oscar.fillna(0), larg, color=cor,
               label=f"{o} ({pct(geral.loc[o, 'taxa_oscar'])} no total)")
    ax.set_xticks(range(len(decadas)))
    ax.set_xticklabels([f"{int(d)}s" for d in decadas])
    ax.yaxis.set_major_formatter(lambda v, _: f"{v * 100:.0f}%")
    a, b = origens[0], origens[-1]
    ax.set_title(f"Coleta '{a}': {pct(geral.loc[a, 'taxa_oscar'])} de Oscar, contra "
                 f"{pct(geral.loc[b, 'taxa_oscar'])} em '{b}'", loc="left", fontsize=11)
    ax.set_ylabel("Filmes com Oscar (décadas com n ≥ 10)")
    ax.legend(frameon=False, fontsize=9)
    salvar(fig, "controle_origem")


if __name__ == "__main__":
    conferir(verbose=False)  # só desenha se as métricas baterem com a gold
    fig_kpi()
    fig_genero()
    fig_orcamento()
    fig_notas()
    fig_controle()
