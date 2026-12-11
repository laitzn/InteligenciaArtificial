"""Demo no terminal: embaralha o tabuleiro, resolve e anima a solucao.

Exemplos:
    python demo.py                       # estado aleatorio, A* com Manhattan
    python demo.py --algoritmo bfs
    python demo.py --algoritmo gulosa --velocidade 0.1
    python demo.py --estado 8 6 7 2 5 4 3 0 1
    python demo.py --comparar            # roda todos e mostra uma tabela
"""
import argparse
import random
import sys
import time

from src.puzzle import Puzzle
from src.heuristics import misplaced, manhattan, linear_conflict
from src.search import bfs, iddfs, greedy, astar

ALGS = {
    "bfs": ("BFS", lambda p, s: bfs(p, s)),
    "iddfs": ("IDDFS", lambda p, s: iddfs(p, s, node_limit=300_000)),
    "gulosa": ("Gulosa (Manhattan)", lambda p, s: greedy(p, s, manhattan)),
    "astar-pecas": ("A* (Pecas fora)", lambda p, s: astar(p, s, misplaced)),
    "astar": ("A* (Manhattan)", lambda p, s: astar(p, s, manhattan)),
    "astar-lc": ("A* (Conflito linear)", lambda p, s: astar(p, s, linear_conflict)),
}


def animar(p, caminho, atraso):
    for i, st in enumerate(caminho):
        print(f"\nPasso {i}/{len(caminho) - 1}")
        print(p.render(st))
        sys.stdout.flush()
        time.sleep(atraso)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--algoritmo", choices=list(ALGS), default="astar")
    ap.add_argument("--estado", type=int, nargs=9, help="9 numeros, 0 = vazio")
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--velocidade", type=float, default=0.4, help="segundos por passo")
    ap.add_argument("--comparar", action="store_true")
    a = ap.parse_args()

    p = Puzzle(3)
    if a.estado:
        s = tuple(a.estado)
        if sorted(s) != list(range(9)):
            sys.exit("Use cada numero de 0 a 8 exatamente uma vez.")
        if not p.is_solvable(s):
            sys.exit("Esse tabuleiro nao tem solucao (paridade das inversoes).")
    else:
        s = p.random_state(random.Random(a.seed))

    print("Estado inicial:")
    print(p.render(s))

    if a.comparar:
        print(f"\n{'Algoritmo':<24}{'Passos':>8}{'Expandidos':>12}{'Tempo (ms)':>12}")
        for nome, fn in ALGS.values():
            r = fn(p, s)
            passos = r["length"] if r["solved"] else "falhou"
            print(f"{nome:<24}{passos!s:>8}{r['expanded']:>12}{r['time'] * 1000:>12.1f}")
        return

    nome, fn = ALGS[a.algoritmo]
    r = fn(p, s)
    if not r["solved"]:
        sys.exit(f"{nome} nao encontrou solucao ({r['reason']}).")
    print(f"\n{nome}: {r['length']} movimentos, {r['expanded']} nos expandidos, "
          f"{r['time'] * 1000:.1f} ms")
    animar(p, r["path"], a.velocidade)
    print("\nResolvido!")


if __name__ == "__main__":
    main()
