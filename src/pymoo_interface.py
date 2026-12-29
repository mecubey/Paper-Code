from random import Random
import numpy as np
from pymoo.algorithms.soo.nonconvex.ga import GA
from pymoo.core.problem import ElementwiseProblem
from pymoo.core.sampling import Sampling
from pymoo.core.crossover import Crossover
from pymoo.core.mutation import Mutation
from pymoo.optimize import minimize
from src.visualization import visualize
from src.mapf_instance import MAPFInstance
from src.mapf_utils import individual_to_actions
from src.solver.evaluate import fitness
from src.solver.pop_init import pop_init
from src.solver.crossover import crossover
from src.solver.mutation import waypoint_mutation

# this was mostly vibecoded, why is why it is all in a single file
# TODO: explore Pymoo + divide functions into files

# --------------------------------------------------
# Pymoo problem
# --------------------------------------------------
class MapfProblem(ElementwiseProblem):
    def __init__(self,
                 instance: MAPFInstance,
                 w: int,
                 weights: None|list[float]=None):
        super().__init__(n_var=1, n_obj=1)

        self.instance = instance
        self.w = w
        self.weights = weights if weights is not None else [1 / 3] * 3

    def _evaluate(self, x, out, **kwargs):
        individual = x[0]
        out["F"] = fitness(individual, self.instance.dist_tables, self.weights)

# --------------------------------------------------
# Sampling
# --------------------------------------------------
class MapfSampling(Sampling):
    def _do(self, problem: MapfProblem, n_samples: int, **kwargs):
        X = np.empty((n_samples, 1), dtype=object)

        rng = Random(int(np.random.randint(0, 2**32)))
        individuals = pop_init(
            n_samples,
            problem.instance,
            problem.w,
            rng
        )

        for i, individual in enumerate(individuals):
            X[i, 0] = individual

        return X

# --------------------------------------------------
# Crossover
# --------------------------------------------------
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

            rng = Random(int(np.random.randint(0, 2**32)))

            child1, child2 = crossover(
                parent1, parent2, self.k, rng
            )

            Y[0, i, 0] = child1
            Y[1, i, 0] = child2

        return Y

# --------------------------------------------------
# Mutation
# --------------------------------------------------
class MapfMutation(Mutation):

    def __init__(self, k=1, radius=3, prob=1.0):
        super().__init__(prob=prob)
        self.k = k
        self.radius = radius

    def _do(self, problem: MapfProblem, X, **kwargs):
        Y = X.copy()

        for i in range(len(Y)):
            rng = Random(int(np.random.randint(0, 2**32)))

            Y[i, 0] = waypoint_mutation(
                ind=Y[i, 0],
                instance=problem.instance,
                rng=rng,
                w=problem.w,
                k=self.k,
                radius=self.radius
            )

        return Y

# --------------------------------------------------
# Solve one planning window
# --------------------------------------------------
def solve_window(
    instance,
    w,
    pop_size=50,
    n_generations=100,
    crossover_k=1,
    mutation_k=1,
    mutation_radius=3,
    crossover_prob=0.9,
    mutation_prob=1.0,
    weights=None,
    seed=None,
    verbose=False
):
    problem = MapfProblem(instance, w, weights)

    algorithm = GA(
        pop_size=pop_size,
        sampling=MapfSampling(),
        crossover=MapfCrossover(crossover_k, crossover_prob),
        mutation=MapfMutation(
            mutation_k,
            mutation_radius,
            mutation_prob
        ),
        eliminate_duplicates=False
    )

    result = minimize(
        problem,
        algorithm,
        termination=("n_gen", n_generations),
        seed=seed,
        verbose=verbose
    )

    return result

# --------------------------------------------------
# Windowed MAPF
# --------------------------------------------------
def run_windowed_mapf(
    instance: MAPFInstance,
    w: int,
    pop_size=50,
    n_generations=100,
    crossover_k=1,
    mutation_k=1,
    mutation_radius=3,
    crossover_prob=0.9,
    mutation_prob=1.0,
    weights=None,
    seed=None,
    verbose=False
):
    visualize(instance)
    
    window = 0

    while not instance.finished():
        # Find a plan for the current window.
        result = solve_window(
            instance=instance,
            w=w,
            pop_size=pop_size,
            n_generations=n_generations,
            crossover_k=crossover_k,
            mutation_k=mutation_k,
            mutation_radius=mutation_radius,
            crossover_prob=crossover_prob,
            mutation_prob=mutation_prob,
            weights=weights,
            seed=None if seed is None else seed + window,
            verbose=verbose
        )

        # Extract the best individual.
        best_individual = result.X[0]

        # Convert paths into action sequences.
        action_sequences = individual_to_actions(best_individual, w)

        # Execute the plan in the actual environment.
        instance.multi_step(action_sequences, vis_env=True)

        window += 1

    return instance