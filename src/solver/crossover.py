from src.mapf_utils import Individual
from random import Random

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