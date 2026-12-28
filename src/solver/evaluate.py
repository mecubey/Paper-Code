from src.mapf_utils import (position_at,
                            manhattan_distance,
                            Path,
                            Individual)
from src.agent import Agents

def count_collisions(ind: Individual) -> tuple[int, int]:
    vertex_collisions = 0
    swap_collisions = 0

    max_length = max((len(path) for path in ind), default=0)

    for t in range(max_length):
        for i in range(len(ind)):
            if not ind[i]:
                continue

            pos_i = position_at(ind[i], t)

            for j in range(i + 1, len(ind)):
                if not ind[j]:
                    continue

                pos_j = position_at(ind[j], t)

                # vertex collision
                if pos_i == pos_j:
                    vertex_collisions += 1

                # swap collision
                if t > 0:
                    prev_i = position_at(ind[i], t - 1)
                    prev_j = position_at(ind[j], t - 1)

                    if (
                        prev_i == pos_j
                        and prev_j == pos_i
                        and prev_i != pos_i
                    ):
                        swap_collisions += 1

    return vertex_collisions, swap_collisions

def fitness(individual: Individual, 
            agents: Agents,
            weights: list[float] = None) -> float:
    if weights is None:
        weights = [1/3, 1/3, 1/3]
    
    # count collisions
    vertex_collisions, swap_collisions = count_collisions(individual)

    # calculate accumulated distance to goals over the entire horizon
    distance_cost = 0

    for path, agent in zip(individual, agents):
        for t in range(max(len(p) for p in individual)):
            pos = position_at(path, t)
            distance_cost += manhattan_distance(pos, agent.goal_pos)

    return (weights[0] * vertex_collisions +
            weights[1] * swap_collisions +
            weights[2] * distance_cost) 
