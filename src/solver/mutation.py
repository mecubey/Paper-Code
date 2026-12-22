from .solver_utils import Individual
from src.solver.astar import astar
from src.mapf_instance import MAPFInstance
from src.mapf_utils import Position
import random

# TODO: Make rng seedable (from solver class).

def uniform_mutation_selection(k: int, ind: Individual) -> list[int]:
    """
    Uniformly select k distinct paths from an individual.

    Returns the indices of the selected paths.
    """
    if not 0 <= k <= len(ind):
        raise ValueError("k must be between 0 and the number of paths.")

    return random.sample(range(len(ind)), k)

def select_segment(path: list[Position]) -> tuple[int, int]:
    """
    Select a random segment of a path.

    Returns the indices (a, b), where a < b.
    The segment between these indices will be replaced.
    The positions at a and b are retained as connection endpoints.
    """
    if len(path) < 3:
        raise ValueError("Path must contain at least 3 positions.")

    a, b = sorted(random.sample(range(len(path)), 2))

    return a, b

def select_waypoint(*, 
                    path: list[Position],
                    a: int,
                    b: int,
                    instance: MAPFInstance,
                    radius: int) -> Position | None:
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

    return random.choice(list(candidates))

def waypoint_mutation(*,
                      ind: Individual,
                      instance: MAPFInstance,
                      k: int = 1,
                      radius: int = 3) -> Individual:
    """
    Select k paths and choose a replacement segment and waypoint
    for each selected path.
    """
    mutated = [path.copy() for path in ind]

    selected_paths = uniform_mutation_selection(k, mutated)

    for path_idx in selected_paths:

        path = mutated[path_idx]

        a, b = select_segment(path)

        waypoint = select_waypoint(
            path,
            a,
            b,
            instance,
            radius
        )

        if waypoint is None:
            continue

        prefix = path[:a + 1]
        suffix = path[b:]

        # connect prefix endpoint to waypoint
        first_connection = astar(
            prefix[-1],
            waypoint,
            instance
        )

        if first_connection is None:
            continue

        # connect waypoint to suffix starting point
        second_connection = astar(
            waypoint,
            suffix[0],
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

    return mutated