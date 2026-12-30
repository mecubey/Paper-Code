from random import Random
from src.mapf_instance import MAPFInstance
from src.mapf_utils import (Individual,
                            Population)
from src.solver.low_level.astar import astar
from src.solver.repair import repair_length
from .problem import MapfProblem
from pymoo.core.sampling import Sampling
import numpy as np

def random_walk_individual(
    instance: MAPFInstance,
    w: int,
    rng: Random,
) -> Individual:
    """Generate an individual by independently random-walking each agent."""
    individual: Individual = []

    for agent in instance.agents:
        path = [agent.current_pos]

        while len(path) < w:
            candidates = instance.space.get_neighbours_at(path[-1])
            path.append(rng.choice(candidates))

        individual.append(path)

    return individual

def astar_individual(instance: MAPFInstance, w: int) -> Individual:
    """Generate an individual by planning each agent's path with A*."""
    individual: Individual = []

    for i, agent in enumerate(instance.agents):
        path = astar(
            agent.current_pos,
            agent.goal_pos,
            instance.dist_tables[i],
            instance
        )
        if path is None:
            raise ValueError(
                f"No path found from {agent.current_pos} to {agent.goal_pos}."
            )

        repair_length(
            path=path,
            i=i,
            instance=instance,
            w=w,
        )
        individual.append(path)

    return individual

def pop_init(
    pop_size: int,
    instance: MAPFInstance,
    w: int,
    rng: Random,
) -> Population:
    """Create one A*-initialized individual followed by random-walk individuals."""
    if pop_size < 1:
        raise ValueError("Population size must be at least 1.")

    if w < 1:
        raise ValueError("Planning horizon must be positive.")

    population: Population = [astar_individual(instance, w)]
    for _ in range(pop_size - 1):
        population.append(random_walk_individual(instance, w, rng))

    return population

class MapfSampling(Sampling):
    def _do(self, problem: MapfProblem, n_samples: int, **kwargs):
        X = np.empty((n_samples, 1), dtype=object)

        individuals = pop_init(
            n_samples,
            problem.instance,
            problem.w,
            problem.rng
        )

        for i, individual in enumerate(individuals):
            X[i, 0] = individual

        return X
