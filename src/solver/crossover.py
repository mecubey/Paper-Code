from src.mapf_utils import Individual
from .problem import MapfProblem
from random import Random
from pymoo.core.crossover import Crossover
import numpy as np

def crossover(parent1: Individual,
              parent2: Individual,
              k: int,
              rng: Random) -> tuple[Individual, Individual]:
    n = len(parent1)

    # select k agent indices
    indices = set(rng.sample(range(n), k))

    child1 = [
        parent2[i].copy() if i in indices else parent1[i].copy()
        for i in range(n)
    ]

    child2 = [
        parent1[i].copy() if i in indices else parent2[i].copy()
        for i in range(n)
    ]

    return child1, child2

class MapfCrossover(Crossover):
    def __init__(self, k: int, prob=0.9):
        super().__init__(n_parents=2, n_offsprings=2, prob=prob)
        self.k = k

    def _do(self, problem: MapfProblem, X, **kwargs):
        n_matings = X.shape[1]
        Y = np.empty((2, n_matings, 1), dtype=object)

        for i in range(n_matings):
            parent1 = X[0, i, 0]
            parent2 = X[1, i, 0]

            child1, child2 = crossover(
                parent1, parent2, self.k, problem.rng
            )

            Y[0, i, 0] = child1
            Y[1, i, 0] = child2

        return Y

