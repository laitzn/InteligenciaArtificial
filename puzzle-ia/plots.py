"""Gera graficos e tabelas a partir de results/*.csv"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "results"
ORDEM = ["BFS", "IDDFS", "Gulosa (Manhattan)", "A* (Pecas fora)",
         "A* (Manhattan)", "A* (Conflito linear)"]
CORES = {"BFS": "#7f7f7f", "IDDFS": "#bcbd22", "Gulosa (Manhattan)": "#d62728",
         "A* (Pecas fora)": "#9ecae1", "A* (Manhattan)": "#1f77b4",
         "A* (Conflito linear)": "#08306b"}


def faixa(d):
    if d <= 16: return "<=16"
    if d <= 20: return "17-20"
    if d <= 24: return "21-24"
    return ">=25"


FAIXAS = ["<=16", "17-20", "21-24", ">=25"]


def carregar8():
    df = pd.read_csv(f"{OUT}/resultados_8puzzle.csv")
    # profundidade otima = passos do A* com conflito linear (otimo e admissivel)
    otimo = (df[df.algoritmo == "A* (Conflito linear)"]
             .set_index("instancia")["passos"].rename("otimo"))
    df = df.join(otimo, on="instancia")
    df["faixa"] = df["otimo"].apply(faixa)
    return df


def grafico_barras(df, coluna, titulo, ylabel, arq, log=True, so_resolvidos=True):
    d = df[df.resolveu == 1] if so_resolvidos else df
    g = d.groupby(["faixa", "algoritmo"])[coluna].median().unstack()
    g = g.reindex(index=[f for f in FAIXAS if f in g.index], columns=ORDEM)
    ax = g.plot(kind="bar", figsize=(10, 5), color=[CORES[c] for c in g.columns],
                width=0.85, logy=log, edgecolor="white")
    ax.set_title(titulo)
    ax.set_xlabel("Profundidade da solucao otima (movimentos)")
    ax.set_ylabel(ylabel)
    ax.legend(fontsize=8, ncol=3, loc="upper left")
    lo, hi = ax.get_ylim()
    if log: ax.set_ylim(lo, hi * 8)
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(f"{OUT}/{arq}", dpi=200)
    plt.close()


def main():
    df = carregar8()

    # tabela principal
    t = df.groupby("algoritmo").agg(
        resolvidos=("resolveu", "mean"),
        expandidos_med=("expandidos", "median"),
        expandidos_media=("expandidos", "mean"),
        fronteira_med=("fronteira_max", "median"),
        tempo_med_ms=("tempo_s", lambda x: 1000 * x.median()),
        passos_medio=("passos", "mean"),
    ).reindex(ORDEM)
    t["resolvidos"] = (100 * t["resolvidos"]).round(1)
    t = t.round(1)
    t.to_csv(f"{OUT}/tabela_resumo_8puzzle.csv")
    with open(f"{OUT}/tabela_resumo_8puzzle.md", "w") as f:
        f.write(t.to_markdown())

    # tabela por faixa (nos expandidos, mediana)
    t2 = df[df.resolveu == 1].groupby(["algoritmo", "faixa"])["expandidos"].median().unstack()
    t2 = t2.reindex(index=ORDEM, columns=[f for f in FAIXAS if f in t2.columns]).round(0)
    t2.to_csv(f"{OUT}/tabela_expandidos_por_faixa.csv")
    with open(f"{OUT}/tabela_expandidos_por_faixa.md", "w") as f:
        f.write(t2.to_markdown())

    grafico_barras(df, "expandidos", "Jogo dos 8: nos expandidos (mediana, escala log)",
                   "Nos expandidos", "fig_expandidos.png")
    grafico_barras(df, "tempo_s", "Jogo dos 8: tempo de execucao (mediana, escala log)",
                   "Tempo (s)", "fig_tempo.png")
    grafico_barras(df, "fronteira_max", "Jogo dos 8: tamanho maximo da fronteira (mediana)",
                   "Estados na fronteira", "fig_fronteira.png")

    # otimalidade: tamanho da solucao / otimo
    g = df[(df.resolveu == 1)].copy()
    g["razao"] = g["passos"] / g["otimo"]
    r = g.groupby("algoritmo")["razao"].agg(["mean", "max"]).reindex(ORDEM).round(3)
    r.to_csv(f"{OUT}/tabela_otimalidade.csv")
    gg = g[g.algoritmo == "Gulosa (Manhattan)"]
    fig, ax = plt.subplots(figsize=(5.5, 5))
    ax.scatter(gg["otimo"], gg["passos"], s=14, alpha=.6, color=CORES["Gulosa (Manhattan)"])
    lim = [0, max(gg["passos"].max(), gg["otimo"].max()) + 2]
    ax.plot(lim, lim, "k--", lw=1, label="otimo (A*)")
    ax.set_xlabel("Solucao otima (movimentos)")
    ax.set_ylabel("Solucao da busca gulosa (movimentos)")
    ax.set_title("Qualidade da solucao da gulosa")
    ax.legend()
    plt.tight_layout()
    plt.savefig(f"{OUT}/fig_gulosa_otimalidade.png", dpi=200)
    plt.close()

    # taxa de sucesso do IDDFS por faixa (limite de 200 mil nos)
    s = df[df.algoritmo == "IDDFS"].groupby("faixa")["resolveu"].mean().reindex(FAIXAS) * 100
    fig, ax = plt.subplots(figsize=(5.5, 4))
    s.plot(kind="bar", ax=ax, color=CORES["IDDFS"])
    ax.set_ylabel("% resolvidas (limite 200 mil nos)")
    ax.set_xlabel("Profundidade da solucao otima")
    ax.set_title("IDDFS: taxa de sucesso")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(f"{OUT}/fig_iddfs_sucesso.png", dpi=200)
    plt.close()

    # jogo dos 15
    p15 = f"{OUT}/resultados_15puzzle.csv"
    if os.path.exists(p15):
        d15 = pd.read_csv(p15)
        t15 = d15.groupby("algoritmo").agg(
            resolvidos=("resolveu", "mean"),
            expandidos_med=("expandidos", "median"),
            tempo_med_ms=("tempo_s", lambda x: 1000 * x.median()),
            passos_medio=("passos", "mean")).round(1)
        t15["resolvidos"] = 100 * t15["resolvidos"]
        t15.to_csv(f"{OUT}/tabela_resumo_15puzzle.csv")
        with open(f"{OUT}/tabela_resumo_15puzzle.md", "w") as f:
            f.write(t15.to_markdown())

    print(t.to_string()); print(); print(t2.to_string()); print(); print(r.to_string())
    print(s.round(1).to_string())
    print(df.groupby("faixa")["instancia"].nunique().reindex(FAIXAS).to_string())
    if os.path.exists(p15): print(); print(t15.to_string())


if __name__ == "__main__":
    main()
