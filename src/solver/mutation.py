from src.solver.low_level.astar import astar
from src.solver.repair import repair_individual_length
from src.mapf_instance import MAPFInstance
from src.mapf_utils import (Position,
                            Path,
                            Individual)
from .problem import MapfProblem
from pymoo.core.mutation import Mutation
from random import Random

def uniform_mutation_selection(k: int, ind: Individual, rng: Random) -> list[int]:
    """
    Uniformly select k distinct paths from an individual.

    Returns the indices of the selected paths.
    """
    if not 0 <= k <= len(ind):
        raise ValueError("k must be between 0 and the number of paths.")

    return rng.sample(range(len(ind)), k)

def select_segment(path: Path, rng: Random) -> tuple[int, int]:
    """
    Select a random segment of a path.

    Returns the indices (a, b) where a < b.
    """
    if len(path) < 3:
        raise ValueError("Path must contain at least 3 positions.")

    a, b = sorted(rng.sample(range(len(path)), 2))

    return a, b

def select_waypoint(*, 
                    path: Path,
                    a: int,
                    b: int,
                    instance: MAPFInstance,
                    radius: int,
                    rng: Random) -> Position | None:
    """
    Select a traversable waypoint within Manhattan distance
    'radius' of the removed path segment.

    Returns None if no valid waypoint exists.
    """
    segment = path[a:b + 1]

    candidates = set()

    for x, y in segment:
        # explore positions within the specified radius
        for dx in range(-radius, radius + 1):
            for dy in range(-radius, radius + 1):

                if abs(dx) + abs(dy) > radius:
                    continue

                candidate: Position = (x + dx, y + dy)

                # exclude impossible positions
                if not instance.space.inside_field(candidate):
                    continue

                # exclude walls
                if instance.space.on_wall(candidate):
                    continue

                candidates.add(candidate)

    # exclude the original segment positions
    candidates.difference_update(segment)

    if not candidates:
        return None

    return rng.choice(list(candidates))

def waypoint_mutation(*,
                      ind: Individual,
                      instance: MAPFInstance,
                      rng: Random,
                      w: int,
                      k: int = 1,
                      radius: int = 3) -> Individual:
    """
    Select k paths and choose a replacement segment and waypoint
    for each selected path.
    """
    mutated: Individual = [path.copy() for path in ind]

    selected_paths = uniform_mutation_selection(k, mutated, rng)

    for path_idx in selected_paths:
        path = mutated[path_idx]
        a, b = select_segment(path, rng)

        waypoint = select_waypoint(
            path=path,
            a=a,
            b=b,
            instance=instance,
            radius=radius,
            rng=rng
        )

        if waypoint is None:
            continue

        prefix = path[:a + 1]
        suffix = path[b:]

        # connect prefix endpoint to waypoint
        first_connection = astar(
            prefix[-1],
            waypoint,
            instance.dist_tables[path_idx],
            instance
        )

        if first_connection is None:
            continue

        # connect waypoint to suffix starting point
        second_connection = astar(
            waypoint,
            suffix[0],
            instance.dist_tables[path_idx],
            instance
        )

        if second_connection is None:
            continue

        # concatenate paths, avoiding duplicate endpoints
        new_path = (
            prefix
            + first_connection[1:]
            + second_connection[1:]
            + suffix[1:]
        )

        mutated[path_idx] = new_path

    repair_individual_length(
        mutated,
        instance.agents,
        instance,
        w
    )

    return mutated 

class MapfMutation(Mutation):
    def __init__(self, k=1, radius=3, prob=1.0):
        super().__init__(prob=prob)
        self.k = k
        self.radius = radius

    def _do(self, problem: MapfProblem, X, **kwargs):
        Y = X.copy()

        for i in range(len(Y)):
            Y[i, 0] = waypoint_mutation(
                ind=Y[i, 0],
                instance=problem.instance,
                rng=problem.rng,
                w=problem.w,
                k=self.k,
                radius=self.radius
            )

        return Y

