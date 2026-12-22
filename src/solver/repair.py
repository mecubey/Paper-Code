from .astar import astar
from src.mapf_utils import Position
from src.mapf_instance import MAPFInstance

def repair(*,
           goal: Position,
           path: list[Position],
           instance: MAPFInstance,
           w: int):
    """
    Repairs a path to ensure that it has exactly w positions.

    If the path is longer than w, it is truncated. If it is shorter than w,
    A* is used to extend it from its current endpoint towards the specified
    goal. If the extended path is still shorter than w, the agent waits at
    its final position until the required length is reached.

    Args:
        goal (Position): The original goal position of the agent.
        path (list[Position]): The path to repair. Modified in place.
        instance (MAPFInstance): 
            The MAPF instance providing the map and
            necessary information for A* search.
        w (int): The required path length (planning horizon).
    """
    if len(path) > w:
        path[:] = path[:w]
        return

    if len(path) < w:
        extension = astar(
            path[-1],
            goal,
            instance
        )

        if extension is None:
            return

        path.extend(extension[1:])

    path[:] = path[:w]

    if len(path) < w:
        path.extend([path[-1]] * (w - len(path)))