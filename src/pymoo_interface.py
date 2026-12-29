from random import Random
from pymoo.algorithms.soo.nonconvex.ga import GA
from pymoo.core.crossover import Crossover
from pymoo.core.mutation import Mutation
from pymoo.core.problem import ElementwiseProblem
from pymoo.core.sampling import Sampling
from pymoo.optimize import minimize
from src.mapf_instance import MAPFInstance
from src.solver.crossover import crossover
from src.solver.evaluate import fitness
from src.solver.mutation import waypoint_mutation
from src.solver.pop_init import pop_init
import numpy as np

class MapfProblem(ElementwiseProblem):
    """Single-objective MAPF problem using an Individual as its decision variable."""

    def __init__(
        self,
        instance: MAPFInstance,
        w: int,
        weights: list[float] | None = None,
    ):
        super().__init__(n_var=1, n_obj=1)
        self.instance = instance
        self.w = w
        self.weights = weights if weights is not None else [1 / 3] * 3

    def _evaluate(self, x, out, *args, **kwargs):
        individual = x[0]
        out["F"] = fitness(individual, self.instance.agents, self.weights)

class MapfSampling(Sampling):
    def _do(self, problem, n_samples, **kwargs):
        X = np.empty((n_samples, 1), dtype=object)
        individuals = pop_init(n_samples, problem.instance, problem.w)

        for i, individual in enumerate(individuals):
            X[i, 0] = individual

        return X

class MapfCrossover(Crossover):
    def __init__(self, k: int, prob: float = 0.9):
        super().__init__(n_parents=2, n_offsprings=2, prob=prob)
        self.k = k

    def _do(self, problem, X, **kwargs):
        _, n_matings, _ = X.shape
        Y = np.empty((2, n_matings, 1), dtype=object)

        # pymoo supplies parents as (n_parents, n_matings, n_var)
        for mating in range(n_matings):
            parent1 = X[0, mating, 0]
            parent2 = X[1, mating, 0]
            child1, child2 = crossover(
                parent1, parent2, self.k, Random(
                    int(np.random.randint(0, 2**32))
                )
            )
            Y[0, mating, 0] = child1
            Y[1, mating, 0] = child2

        return Y

class MapfMutation(Mutation):
    def __init__(
        self,
        k: int = 1,
        radius: int = 3,
        prob: float = 1.0,
    ):
        super().__init__(prob=prob)
        self.k = k
        self.radius = radius

    def _do(self, problem, X, **kwargs):
        Y = X.copy()

        for i in range(len(Y)):
            Y[i, 0] = waypoint_mutation(
                ind=Y[i, 0],
                instance=problem.instance,
                rng=Random(int(np.random.randint(0, 2**32))),
                w=problem.w,
                k=self.k,
                radius=self.radius,
            )

        return Y

def solve_mapf(
    instance: MAPFInstance,
    w: int,
    pop_size: int = 50,
    n_generations: int = 100,
    crossover_k: int = 1,
    mutation_k: int = 1,
    mutation_radius: int = 3,
    crossover_prob: float = 0.9,
    mutation_prob: float = 1.0,
    weights: list[float] | None = None,
    seed: int | None = None,
    verbose: bool = False,
):
    """Run a basic single-objective genetic algorithm for the MAPF instance."""
    if w < 1:
        raise ValueError("Planning horizon must be positive.")
    if pop_size < 2:
        raise ValueError("Population size must be at least 2.")
    if not 0 <= crossover_k <= instance.num_agents:
        raise ValueError("crossover_k must be between 0 and num_agents.")
    if not 0 <= mutation_k <= instance.num_agents:
        raise ValueError("mutation_k must be between 0 and num_agents.")

    problem = MapfProblem(instance, w, weights)

    algorithm = GA(
        pop_size=pop_size,
        sampling=MapfSampling(),
        crossover=MapfCrossover(crossover_k, crossover_prob),
        mutation=MapfMutation(mutation_k, mutation_radius, mutation_prob),
        eliminate_duplicates=False,
    )

    return minimize(
        problem,
        algorithm,
        termination=("n_gen", n_generations),
        seed=seed,
        verbose=verbose,
    )
