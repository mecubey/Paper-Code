from .problem import MapfProblem
from .pop_init import MapfSampling
from .crossover import MapfCrossover
from .mutation import MapfMutation
from src.visualization import visualize
from src.mapf_instance import MAPFInstance
from src.mapf_utils import individual_to_actions
from random import Random
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.optimize import minimize
import numpy as np

class Solver:
    def __init__(
        self,
        instance: MAPFInstance,
        w: int = 6,
        seed: int|None = None,
        pop_size=50,
        n_generations=100,
        crossover_k=1,
        mutation_k=1,
        mutation_radius=3,
        crossover_prob=0.9,
        mutation_prob=1.0,
    ):
        self.seed = seed
        self.rng = Random(seed)
        self.instance = instance
        self.w = w
        self.pop_size = pop_size
        self.n_generations = n_generations
        self.crossover_k = crossover_k
        self.mutation_k = mutation_k
        self.mutation_radius = mutation_radius
        self.crossover_prob = crossover_prob
        self.mutation_prob = mutation_prob

    def solve_window(self, verbose=False):
        """
        Solve one planning window of length w.
        Returns the set of best paths (pareto front).
        """
        problem = MapfProblem(self.instance, self.w, self.rng)

        algorithm = NSGA2(
            pop_size=self.pop_size,
            sampling=MapfSampling(),
            crossover=MapfCrossover(self.crossover_k, self.crossover_prob),
            mutation=MapfMutation(
                self.mutation_k,
                self.mutation_radius,
                self.mutation_prob
            ),
            eliminate_duplicates=False
        )

        result = minimize(
            problem,
            algorithm,
            termination=("n_gen", self.n_generations),
            seed=self.seed,
            verbose=verbose
        )

        return result

    def solve(self, verbose=False, vis_env=False):
        """Solve an entire MAPF instance."""
        if vis_env:
            visualize(self.instance)

        while not self.instance.finished():
            # find a plan for the current window
            result = self.solve_window(verbose=verbose)

            # extract individual with the least # of collisions
            collision_costs = result.F[:, 0] + result.F[:, 1]
            best_idx = np.argmin(collision_costs)

            best_individual = result.X[best_idx, 0]

            # convert paths into action sequences
            action_sequences = individual_to_actions(best_individual, self.w)

            if vis_env:
                input(f"Computed new actions. Press Enter to step through {self.w} actions.")

            # execute the plan in the actual environment
            for t in range(len(action_sequences[0])):
                joint_action = [agent_actions[t] for agent_actions in action_sequences]
                self.instance.step(joint_action)
                if vis_env:
                    visualize(self.instance)
                    input()

                if self.instance.finished():
                    break
