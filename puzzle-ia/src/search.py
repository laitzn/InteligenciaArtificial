"""Algoritmos de busca. Todos retornam um dicionario com metricas."""
import heapq
import time
from collections import deque
from itertools import count


class NodeLimit(Exception):
    pass


def _result(solved, path, expanded, generated, max_frontier, t0, reason=""):
    return {
        "solved": solved,
        "path": path,
        "length": (len(path) - 1) if path else None,
        "expanded": expanded,
        "generated": generated,
        "max_frontier": max_frontier,
        "time": time.perf_counter() - t0,
        "reason": reason,
    }


def _rebuild(parent, state):
    path = []
    while state is not None:
        path.append(state)
        state = parent[state]
    return path[::-1]


def bfs(puzzle, start, node_limit=None):
    t0 = time.perf_counter()
    parent = {start: None}
    frontier = deque([start])
    expanded = generated = 0
    max_frontier = 1
    if puzzle.is_goal(start):
        return _result(True, [start], 0, 1, 1, t0)
    while frontier:
        s = frontier.popleft()
        expanded += 1
        if node_limit and expanded > node_limit:
            return _result(False, None, expanded, generated, max_frontier, t0, "limite")
        for nxt in puzzle.successors(s):
            if nxt in parent:
                continue
            parent[nxt] = s
            generated += 1
            if puzzle.is_goal(nxt):
                return _result(True, _rebuild(parent, nxt), expanded, generated,
                               max(max_frontier, len(frontier)), t0)
            frontier.append(nxt)
        max_frontier = max(max_frontier, len(frontier))
    return _result(False, None, expanded, generated, max_frontier, t0, "esgotou")


def iddfs(puzzle, start, node_limit=500_000, max_depth=40):
    """Busca em profundidade iterativa (DFS limitada com limite crescente).
    Checa ciclos apenas no caminho atual, entao usa memoria O(profundidade)."""
    t0 = time.perf_counter()
    counters = {"expanded": 0, "generated": 0}

    def dls(state, depth, path, on_path):
        if puzzle.is_goal(state):
            return list(path)
        if depth == 0:
            return None
        counters["expanded"] += 1
        if counters["expanded"] > node_limit:
            raise NodeLimit
        for nxt in puzzle.successors(state):
            if nxt in on_path:
                continue
            counters["generated"] += 1
            path.append(nxt)
            on_path.add(nxt)
            res = dls(nxt, depth - 1, path, on_path)
            path.pop()
            on_path.discard(nxt)
            if res:
                return res
        return None

    try:
        for limit in range(max_depth + 1):
            res = dls(start, limit, [start], {start})
            if res:
                return _result(True, res, counters["expanded"], counters["generated"],
                               len(res), t0)
    except NodeLimit:
        return _result(False, None, counters["expanded"], counters["generated"],
                       0, t0, "limite")
    return _result(False, None, counters["expanded"], counters["generated"], 0, t0, "esgotou")


def greedy(puzzle, start, h, node_limit=None):
    """Busca gulosa pela melhor escolha: prioridade = h(n)."""
    t0 = time.perf_counter()
    tie = count()
    parent = {start: None}
    frontier = [(h(puzzle, start), next(tie), start)]
    seen = {start}
    expanded = generated = 0
    max_frontier = 1
    while frontier:
        _, _, s = heapq.heappop(frontier)
        expanded += 1
        if puzzle.is_goal(s):
            return _result(True, _rebuild(parent, s), expanded, generated, max_frontier, t0)
        if node_limit and expanded > node_limit:
            return _result(False, None, expanded, generated, max_frontier, t0, "limite")
        for nxt in puzzle.successors(s):
            if nxt in seen:
                continue
            seen.add(nxt)
            parent[nxt] = s
            generated += 1
            heapq.heappush(frontier, (h(puzzle, nxt), next(tie), nxt))
        max_frontier = max(max_frontier, len(frontier))
    return _result(False, None, expanded, generated, max_frontier, t0, "esgotou")


def astar(puzzle, start, h, node_limit=None):
    """A*: prioridade f(n) = g(n) + h(n). Otimo se h for admissivel."""
    t0 = time.perf_counter()
    tie = count()
    g = {start: 0}
    parent = {start: None}
    h0 = h(puzzle, start)
    frontier = [(h0, h0, next(tie), start)]
    closed = set()
    expanded = generated = 0
    max_frontier = 1
    while frontier:
        f, _, _, s = heapq.heappop(frontier)
        if s in closed:
            continue
        closed.add(s)
        expanded += 1
        if puzzle.is_goal(s):
            return _result(True, _rebuild(parent, s), expanded, generated, max_frontier, t0)
        if node_limit and expanded > node_limit:
            return _result(False, None, expanded, generated, max_frontier, t0, "limite")
        gs = g[s] + 1
        for nxt in puzzle.successors(s):
            if nxt in closed:
                continue
            if nxt not in g or gs < g[nxt]:
                g[nxt] = gs
                parent[nxt] = s
                generated += 1
                hn = h(puzzle, nxt)
                heapq.heappush(frontier, (gs + hn, hn, next(tie), nxt))
        max_frontier = max(max_frontier, len(frontier))
    return _result(False, None, expanded, generated, max_frontier, t0, "esgotou")
