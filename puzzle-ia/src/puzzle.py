"""Modelagem do problema do N-puzzle (jogo dos 8 / jogo dos 15).

Estado: tupla de n*n inteiros; 0 representa a casa vazia.
"""
import random


class Puzzle:
    def __init__(self, n=3):
        self.n = n
        self.size = n * n
        self.goal = tuple(list(range(1, self.size)) + [0])
        # posicao (linha, coluna) de cada peca no objetivo
        self.goal_pos = {v: divmod(i, n) for i, v in enumerate(self.goal)}
        self._moves = [self._neighbors_of_index(i) for i in range(self.size)]

    def _neighbors_of_index(self, i):
        n = self.n
        r, c = divmod(i, n)
        out = []
        if r > 0:
            out.append(i - n)
        if r < n - 1:
            out.append(i + n)
        if c > 0:
            out.append(i - 1)
        if c < n - 1:
            out.append(i + 1)
        return out

    def is_goal(self, state):
        return state == self.goal

    def successors(self, state):
        """Gera (novo_estado) trocando o vazio com cada vizinho."""
        z = state.index(0)
        for j in self._moves[z]:
            s = list(state)
            s[z], s[j] = s[j], s[z]
            yield tuple(s)

    def is_solvable(self, state):
        inv = 0
        flat = [x for x in state if x != 0]
        for i in range(len(flat)):
            for j in range(i + 1, len(flat)):
                if flat[i] > flat[j]:
                    inv += 1
        if self.n % 2 == 1:
            return inv % 2 == 0
        row_from_bottom = self.n - state.index(0) // self.n
        return (inv + row_from_bottom) % 2 == 1

    def random_state(self, rng=random):
        """Estado aleatorio uniforme entre os solucionaveis."""
        while True:
            s = list(range(self.size))
            rng.shuffle(s)
            s = tuple(s)
            if self.is_solvable(s):
                return s

    def scramble(self, steps, rng=random):
        """Embaralha fazendo `steps` movimentos validos a partir do objetivo
        (sem desfazer o movimento anterior). Sempre solucionavel."""
        state, prev = self.goal, None
        for _ in range(steps):
            options = [s for s in self.successors(state) if s != prev]
            prev, state = state, rng.choice(options)
        return state

    def render(self, state):
        w = len(str(self.size - 1))
        rows = []
        for r in range(self.n):
            row = state[r * self.n:(r + 1) * self.n]
            rows.append(" ".join(("." if v == 0 else str(v)).rjust(w) for v in row))
        return "\n".join(rows)
