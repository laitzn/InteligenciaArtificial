"""Heuristicas admissiveis para o N-puzzle."""


def zero(puzzle, state):
    """h = 0 (transforma A* em busca de custo uniforme). Usada como baseline."""
    return 0


def misplaced(puzzle, state):
    """Numero de pecas fora do lugar (sem contar o vazio)."""
    return sum(1 for v, g in zip(state, puzzle.goal) if v != 0 and v != g)


def manhattan(puzzle, state):
    """Soma das distancias de Manhattan de cada peca ate a posicao-objetivo."""
    n = puzzle.n
    total = 0
    for i, v in enumerate(state):
        if v == 0:
            continue
        r, c = divmod(i, n)
        gr, gc = puzzle.goal_pos[v]
        total += abs(r - gr) + abs(c - gc)
    return total


def linear_conflict(puzzle, state):
    """Manhattan + 2 por cada conflito linear.

    Duas pecas estao em conflito linear se estao na mesma linha (ou coluna)
    que e a sua linha (coluna) objetivo, mas em ordem invertida. Uma delas
    precisa sair da linha e voltar, custando pelo menos 2 movimentos extras.
    """
    n = puzzle.n
    h = manhattan(puzzle, state)
    # linhas
    for r in range(n):
        tiles = []
        for c in range(n):
            v = state[r * n + c]
            if v != 0 and puzzle.goal_pos[v][0] == r:
                tiles.append(puzzle.goal_pos[v][1])
        h += 2 * _min_removals_to_sort(tiles)
    # colunas
    for c in range(n):
        tiles = []
        for r in range(n):
            v = state[r * n + c]
            if v != 0 and puzzle.goal_pos[v][1] == c:
                tiles.append(puzzle.goal_pos[v][0])
        h += 2 * _min_removals_to_sort(tiles)
    return h


def _min_removals_to_sort(seq):
    """Quantas pecas precisam sair da linha/coluna para o resto ficar
    em ordem crescente = len(seq) - (maior subsequencia crescente)."""
    if not seq:
        return 0
    lis = []
    for x in seq:
        # LIS simples O(k^2); k <= 4 aqui
        best = 1
        for j in range(len(lis)):
            if seq[j] < x and lis[j] + 1 > best:
                best = lis[j] + 1
        lis.append(best)
    return len(seq) - max(lis)


HEURISTICS = {
    "misplaced": misplaced,
    "manhattan": manhattan,
    "linear_conflict": linear_conflict,
}
