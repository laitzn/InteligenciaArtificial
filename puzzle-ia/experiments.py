"""Executa os experimentos e grava results/*.csv

Uso:
    python experiments.py --n 3 --amostras 200 --seed 42
    python experiments.py --n 4 --amostras 30 --embaralhar 45 --limite 300000
"""
import argparse
import csv
import os
import random
from multiprocessing import Pool

from src.puzzle import Puzzle
from src.heuristics import misplaced, manhattan, linear_conflict
from src.search import bfs, iddfs, greedy, astar

ALGORITMOS_8 = {
    "BFS": lambda p, s, lim: bfs(p, s, lim),
    "IDDFS": lambda p, s, lim: iddfs(p, s, node_limit=200_000),
    "Gulosa (Manhattan)": lambda p, s, lim: greedy(p, s, manhattan, lim),
    "A* (Pecas fora)": lambda p, s, lim: astar(p, s, misplaced, lim),
    "A* (Manhattan)": lambda p, s, lim: astar(p, s, manhattan, lim),
    "A* (Conflito linear)": lambda p, s, lim: astar(p, s, linear_conflict, lim),
}

ALGORITMOS_15 = {
    "Gulosa (Manhattan)": lambda p, s, lim: greedy(p, s, manhattan, lim),
    "A* (Manhattan)": lambda p, s, lim: astar(p, s, manhattan, lim),
    "A* (Conflito linear)": lambda p, s, lim: astar(p, s, linear_conflict, lim),
}


def _run(args):
    n, idx, state, algs, limite = args
    puzzle = Puzzle(n)
    table = ALGORITMOS_8 if n == 3 else ALGORITMOS_15
    rows = []
    for nome in algs:
        r = table[nome](puzzle, state, limite)
        rows.append({
            "n": n, "instancia": idx, "estado": "".join(map(str, state)) if n == 3 else str(state),
            "algoritmo": nome, "resolveu": int(r["solved"]), "motivo": r["reason"],
            "passos": r["length"] if r["length"] is not None else "",
            "expandidos": r["expanded"], "gerados": r["generated"],
            "fronteira_max": r["max_frontier"], "tempo_s": round(r["time"], 5),
        })
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=3, choices=[3, 4])
    ap.add_argument("--amostras", type=int, default=200)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--embaralhar", type=int, default=45, help="passos de embaralhamento (so n=4)")
    ap.add_argument("--limite", type=int, default=None, help="limite de nos expandidos")
    args = ap.parse_args()

    rng = random.Random(args.seed)
    puzzle = Puzzle(args.n)
    if args.n == 3:
        estados = [puzzle.random_state(rng) for _ in range(args.amostras)]
        algs = list(ALGORITMOS_8)
    else:
        estados = [puzzle.scramble(args.embaralhar, rng) for _ in range(args.amostras)]
        algs = list(ALGORITMOS_15)

    jobs = [(args.n, i, s, algs, args.limite) for i, s in enumerate(estados)]
    with Pool() as pool:
        out = []
        for k, rows in enumerate(pool.imap(_run, jobs), 1):
            out.extend(rows)
            if k % 20 == 0:
                print(f"{k}/{len(jobs)} instancias")

    os.makedirs("results", exist_ok=True)
    nome = f"results/resultados_{args.n*args.n-1}puzzle.csv"
    with open(nome, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    print("Gravado em", nome)


if __name__ == "__main__":
    main()
