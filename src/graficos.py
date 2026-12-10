"""Gráficos da apresentação. Todo número vem de consulta() (catálogo), nunca de
uma conta nova: assim o gráfico mostra exatamente a métrica definida.

Cada gráfico responde à pergunta da exploração (P1, P2, P3) e à ressalva que a
própria exploração fez: os números misturam duas origens de coleta, e a origem
puxa a taxa de indicação ao Oscar. Por isso P1 e P2 têm também uma versão DENTRO de cada origem.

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
AZUL, CINZA, LARANJA, GRAFITE = "#2563eb", "#94a3b8", "#d97706", "#475569"

plt.rcParams.update({"font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.dpi": 150})


def pct(x, casas=1):
    return f"{x * 100:.{casas}f}%".replace(".", ",")


def pp(x):
    return f"{x * 100:+.1f}".replace(".", ",") + " p.p."


def eixo_pct(ax, eixo="y"):
    fmt = lambda v, _: f"{v * 100:.0f}%"
    (ax.yaxis if eixo == "y" else ax.xaxis).set_major_formatter(fmt)


def salvar(fig, nome):
    caminho = SAIDA / f"metricas_{nome}.png"
    fig.savefig(caminho, bbox_inches="tight")
    plt.close(fig)
    print("gerado:", caminho)


# 1) KPI: um cartão com o número da gestão ----------------------------------
def fig_kpi():
    taxa = consulta("taxa_oscar_indicacao")
    n_oscar_indicacao, base = consulta("n_oscar_indicacao"), consulta("n_base_oscar")
    fig, ax = plt.subplots(figsize=(5, 2.4))
    ax.axis("off")
    ax.text(0.02, 0.80, "taxa_oscar_indicacao (KPI): indicados ao Oscar", fontsize=12, color=GRAFITE, transform=ax.transAxes)
    ax.text(0.02, 0.30, pct(taxa), fontsize=44, weight="bold", color=AZUL, transform=ax.transAxes)
    ax.text(0.02, 0.02, f"{int(n_oscar_indicacao)} filmes indicados ao Oscar em {int(base)} com dado do OMDB\n"
            "(parte guardada fora)", fontsize=9, color=GRAFITE, transform=ax.transAxes)
    salvar(fig, "kpi")


# 2) P1: gênero (a amostra toda e dentro de cada origem) ----------------------
def fig_genero():
    df = consulta(["taxa_oscar_indicacao_genero", "n_base_oscar_genero"], ["genero_nome"])
    df = df[df.n_base_oscar_genero >= N_MIN].sort_values("taxa_oscar_indicacao_genero")
    taxa = df.set_index("genero_nome").taxa_oscar_indicacao_genero
    posicao = list(taxa.sort_values(ascending=False).index).index("Drama") + 1

    par = consulta(["taxa_oscar_indicacao_genero", "n_base_oscar_genero"], ["genero_nome", "origem_coleta"],
                   recorte="genero_nome IN ('Drama', 'Comédia')")
    origens = sorted(par.origem_coleta.unique())
    dif = {o: par[(par.origem_coleta == o) & (par.genero_nome == "Drama")].taxa_oscar_indicacao_genero.item()
           - par[(par.origem_coleta == o) & (par.genero_nome == "Comédia")].taxa_oscar_indicacao_genero.item()
           for o in origens}

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 0.4 * len(df) + 1.8),
                                   gridspec_kw={"width_ratios": [1.5, 1]})
    cores = [AZUL if g == "Drama" else LARANJA if g == "Comédia" else CINZA for g in df.genero_nome]
    barras = ax1.barh(df.genero_nome, df.taxa_oscar_indicacao_genero, color=cores)
    for b, (_, r) in zip(barras, df.iterrows()):
        ax1.text(b.get_width() + 0.005, b.get_y() + b.get_height() / 2,
                 f"{pct(r.taxa_oscar_indicacao_genero)}  (n={int(r.n_base_oscar_genero)})", va="center", fontsize=9)
    ax1.set_xlim(0, df.taxa_oscar_indicacao_genero.max() * 1.3)
    eixo_pct(ax1, "x")
    relacao = "acima de" if taxa["Drama"] > taxa["Comédia"] else "abaixo de"
    ax1.set_title(f"Amostra toda: Drama ({pct(taxa['Drama'])}) fica {relacao} Comédia "
                  f"({pct(taxa['Comédia'])}) e é o {posicao}º gênero", loc="left", fontsize=10)
    ax1.set_xlabel(f"Filmes indicados ao Oscar (gêneros com n ≥ {N_MIN}; um filme conta em cada gênero dele)")

    larg = 0.38
    for i, (g, cor) in enumerate([("Drama", AZUL), ("Comédia", LARANJA)]):
        sub = par[par.genero_nome == g].set_index("origem_coleta").reindex(origens)
        xs = [k + (i - 0.5) * larg for k in range(len(origens))]
        ax2.bar(xs, sub.taxa_oscar_indicacao_genero, larg, color=cor, label=g)
        for x, (_, r) in zip(xs, sub.iterrows()):
            ax2.text(x, r.taxa_oscar_indicacao_genero + 0.01, f"{r.taxa_oscar_indicacao_genero * 100:.0f}%\nn={int(r.n_base_oscar_genero)}",
                     ha="center", fontsize=8)
    ax2.set_xticks(range(len(origens)))
    ax2.set_xticklabels([f"{o.replace('_', ' ')}\nDrama − Comédia:\n{pp(dif[o])}" for o in origens], fontsize=9)
    eixo_pct(ax2)
    ax2.set_ylim(0, par.taxa_oscar_indicacao_genero.max() * 1.3)
    ax2.set_title("Dentro de cada coleta, a diferença muda", loc="left", fontsize=10)
    ax2.legend(frameon=False)
    salvar(fig, "genero")


# 3) P2: orçamento (e franquia; e dentro de cada origem) ------------------------
def fig_orcamento():
    df = consulta(["taxa_oscar_indicacao", "n_base_oscar"], ["faixa_orcamento", "tem_franquia"],
                  recorte="faixa_orcamento IS NOT NULL")
    faixas = sorted(df.faixa_orcamento.unique())
    fig, ax = plt.subplots(figsize=(7, 4))
    larg = 0.38
    for i, (fr, cor, rot) in enumerate([(False, CINZA, "fora de franquia"), (True, AZUL, "franquia")]):
        sub = df[df.tem_franquia == fr].set_index("faixa_orcamento").reindex(faixas)
        xs = [k + (i - 0.5) * larg for k in range(len(faixas))]
        ax.bar(xs, sub.taxa_oscar_indicacao.fillna(0), larg, color=cor, label=rot)
        for x, (_, r) in zip(xs, sub.iterrows()):
            if r.taxa_oscar_indicacao == r.taxa_oscar_indicacao:  # não é NaN
                ax.text(x, r.taxa_oscar_indicacao + 0.01, f"{r.taxa_oscar_indicacao * 100:.0f}%\nn={int(r.n_base_oscar)}",
                        ha="center", fontsize=8)
    ax.set_xticks(range(len(faixas)))
    ax.set_xticklabels([f"{f}\n" + ("menor orçamento" if f == faixas[0] else "maior orçamento" if f == faixas[-1] else "")
                        for f in faixas])
    eixo_pct(ax)
    ax.set_ylim(0, df.taxa_oscar_indicacao.max() * 1.3)
    ax.set_title("Amostra toda: quanto maior o orçamento, maior a taxa de indicação ao Oscar", loc="left", fontsize=11)
    ax.set_ylabel("Filmes indicados ao Oscar")
    ax.legend(frameon=False)
    salvar(fig, "orcamento")


def fig_orcamento_origem():
    N_CEL = 10  # células com menos filmes que isto ficam esmaecidas e fora da conta
    df = consulta(["taxa_oscar_indicacao", "n_base_oscar"], ["faixa_orcamento", "origem_coleta"],
                  recorte="faixa_orcamento IS NOT NULL")
    faixas = sorted(df.faixa_orcamento.unique())
    origens = sorted(df.origem_coleta.unique())
    cores = [AZUL, LARANJA, CINZA, GRAFITE]
    saltos, fracos = {}, []
    fig, ax = plt.subplots(figsize=(8.5, 4.3))
    larg = 0.8 / len(origens)
    for i, o in enumerate(origens):
        sub = df[df.origem_coleta == o].set_index("faixa_orcamento").reindex(faixas)
        xs = [k + (i - (len(origens) - 1) / 2) * larg for k in range(len(faixas))]
        for x, (f, r) in zip(xs, sub.iterrows()):
            if r.taxa_oscar_indicacao != r.taxa_oscar_indicacao:
                continue
            fraco = r.n_base_oscar < N_CEL
            ax.bar(x, r.taxa_oscar_indicacao, larg, color=cores[i % 4], alpha=0.3 if fraco else 1,
                   hatch="//" if fraco else None, label=o if f == faixas[0] else None)
            ax.text(x, r.taxa_oscar_indicacao + 0.01, f"{r.taxa_oscar_indicacao * 100:.0f}%\nn={int(r.n_base_oscar)}"
                    + ("\n(poucos)" if fraco else ""), ha="center", fontsize=7)
            if fraco:
                fracos.append(f"{o} {f}")
        ok = sub[sub.n_base_oscar >= N_CEL]
        if f"{faixas[0]}" in ok.index and f"{faixas[-1]}" in ok.index:
            saltos[o] = ok.taxa_oscar_indicacao.loc[faixas[-1]] - ok.taxa_oscar_indicacao.loc[faixas[0]]
    ax.set_xticks(range(len(faixas)))
    ax.set_xticklabels(faixas)
    eixo_pct(ax)
    ax.set_ylim(0, df.taxa_oscar_indicacao.max() * 1.35)
    partes = [f"{pp(v)} em '{o}'" for o, v in saltos.items()]
    sem = [o for o in origens if o not in saltos]
    titulo = "Dentro de cada coleta, Q4 menos Q1: " + "; ".join(partes)
    if sem:
        titulo += f"\n(sem cálculo em {', '.join(sem)}: faixa com menos de {N_CEL} filmes)"
    ax.set_title(titulo, loc="left", fontsize=10)
    ax.set_ylabel("Filmes indicados ao Oscar")
    ax.legend(frameon=False)
    salvar(fig, "orcamento_origem")


# 4) P3: taxa de indicação ao Oscar por faixa de Metascore e de IMDb (a definição da exploração) ----
def fig_notas():
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 4), sharey=True)
    difs = {}
    for ax, dim, tit in zip(axs, ["faixa_metascore", "faixa_imdb"], ["Metascore", "Nota IMDb"]):
        df = consulta(["taxa_oscar_indicacao", "n_base_oscar"], [dim], recorte=f"{dim} IS NOT NULL")
        rotulos = [f.split(". ", 1)[1] for f in df[dim]]
        cores = [CINZA] * (len(df) - 1) + [AZUL]
        ax.bar(range(len(df)), df.taxa_oscar_indicacao, color=cores, width=0.65)
        for x, (_, r) in enumerate(df.iterrows()):
            ax.text(x, r.taxa_oscar_indicacao + 0.01, f"{r.taxa_oscar_indicacao * 100:.0f}%\nn={int(r.n_base_oscar)}",
                    ha="center", fontsize=8)
        ax.set_xticks(range(len(df)))
        ax.set_xticklabels(rotulos, fontsize=9)
        difs[tit] = df.taxa_oscar_indicacao.iloc[-1] - df.taxa_oscar_indicacao.iloc[0]
        ax.set_title(f"{tit}: {pp(difs[tit])} (faixa mais alta − mais baixa)", fontsize=10, loc="left")
    eixo_pct(axs[0])
    axs[0].set_ylim(0, 1.0)
    axs[0].set_ylabel("Filmes indicados ao Oscar")
    salvar(fig, "notas")


# 5) Controle: origem da coleta (viés de seleção) ---------------------------------
def fig_controle():
    df = consulta(["taxa_oscar_indicacao", "n_base_oscar"], ["origem_coleta", "decada"])
    df = df[df.n_base_oscar >= 10]
    geral = consulta(["taxa_oscar_indicacao", "n_base_oscar"], ["origem_coleta"]).set_index("origem_coleta")
    origens = list(geral.sort_values("taxa_oscar_indicacao", ascending=False).index)
    decadas = sorted(df.decada.unique())
    fig, ax = plt.subplots(figsize=(8, 4))
    larg = 0.8 / len(origens)
    for i, (o, cor) in enumerate(zip(origens, [AZUL, CINZA, LARANJA, GRAFITE])):
        sub = df[df.origem_coleta == o].set_index("decada").reindex(decadas)
        xs = [k + (i - (len(origens) - 1) / 2) * larg for k in range(len(decadas))]
        ax.bar(xs, sub.taxa_oscar_indicacao.fillna(0), larg, color=cor,
               label=f"{o} ({pct(geral.loc[o, 'taxa_oscar_indicacao'])} no total; n={int(geral.loc[o, 'n_base_oscar'])})")
        for x, (_, r) in zip(xs, sub.iterrows()):
            if r.taxa_oscar_indicacao == r.taxa_oscar_indicacao:
                ax.text(x, r.taxa_oscar_indicacao + 0.008, f"n={int(r.n_base_oscar)}", ha="center", fontsize=7)
    ax.set_xticks(range(len(decadas)))
    ax.set_xticklabels([f"{int(d)}s" for d in decadas])
    eixo_pct(ax)
    a, b = origens[0], origens[-1]
    ax.set_title(f"Coleta '{a}': {pct(geral.loc[a, 'taxa_oscar_indicacao'])} indicados ao Oscar, contra "
                 f"{pct(geral.loc[b, 'taxa_oscar_indicacao'])} em '{b}'", loc="left", fontsize=11)
    ax.set_ylabel("Filmes indicados ao Oscar (décadas com n ≥ 10)")
    ax.legend(frameon=False, fontsize=9)
    salvar(fig, "controle_origem")


if __name__ == "__main__":
    conferir(verbose=False)  # só desenha se as métricas baterem com a gold
    fig_kpi()
    fig_controle()
    fig_genero()
    fig_orcamento()
    fig_orcamento_origem()
    fig_notas()
