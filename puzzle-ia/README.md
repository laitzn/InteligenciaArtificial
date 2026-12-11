# Comparação de algoritmos de busca no jogo dos 8 e dos 15

Projeto da disciplina de Inteligência Artificial (esfera: **Busca**).
Compara busca cega e busca informada (com três heurísticas) no problema do N-puzzle,
medindo nós expandidos, tempo, memória (fronteira) e qualidade da solução.

## Estrutura

```
src/puzzle.py       modelo do problema (estados, sucessores, solubilidade, embaralhar)
src/heuristics.py   peças fora do lugar, distância de Manhattan, conflito linear
src/search.py       BFS, IDDFS, busca gulosa, A*
experiments.py      roda os experimentos e grava results/*.csv
plots.py            gera gráficos e tabelas em results/
demo.py             demonstração animada no terminal
```

## Como rodar

```bash
pip install -r requirements.txt

# demo
python demo.py                          # A* com Manhattan num estado aleatório
python demo.py --comparar --seed 3      # tabela comparando todos os algoritmos
python demo.py --algoritmo gulosa --estado 8 6 7 2 5 4 3 0 1

# reproduzir os experimentos do artigo
python experiments.py --n 3 --amostras 200 --seed 42
python experiments.py --n 4 --amostras 30 --embaralhar 45 --limite 300000 --seed 7
python plots.py
```

## Metodologia resumida

- **Jogo dos 8:** 200 estados iniciais aleatórios e solucionáveis (seed 42), agrupados pela
  profundidade da solução ótima (obtida pelo A* com heurística admissível).
- **Jogo dos 15:** 30 estados gerados por 45 movimentos aleatórios a partir do objetivo
  (seed 7), com limite de 300 mil nós. Instâncias *mais fáceis* que as aleatórias uniformes.
- **IDDFS** com limite de 200 mil nós expandidos por instância (falha se estourar).
- Todas as heurísticas foram verificadas como admissíveis em 200 estados (0 violações).

## Resultados principais (jogo dos 8, 200 instâncias)

| Algoritmo | Resolvidas | Expandidos (mediana) | Tempo (ms, mediana) | Passos (média) |
|---|---|---|---|---|
| BFS | 100% | 81.933 | 131,7 | 22,4 |
| IDDFS | 18,5%* | >200.000 | 295,8 | 17,7* |
| Gulosa (Manhattan) | 100% | 302 | 1,4 | 44,5 |
| A* (peças fora) | 100% | 8.309 | 37,3 | 22,4 |
| A* (Manhattan) | 100% | 490 | 2,5 | 22,4 |
| A* (conflito linear) | 100% | 250 | 3,0 | 22,4 |

\* O IDDFS só resolveu as instâncias mais rasas; a média de passos vale apenas para elas.

- A* com Manhattan expande cerca de **167x menos nós que a BFS**, e o conflito linear
  reduz outra ~2x, mantendo a solução ótima.
- A busca gulosa é a mais rápida, mas devolve soluções ~2x mais longas que a ótima em média
  (até 3,4x no pior caso).
- A diferença entre as heurísticas cresce com a profundidade da solução.

Gráficos e tabelas completos em `results/`.
