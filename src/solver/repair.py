from src.solver.low_level.astar import astar
from src.mapf_utils import (Position,
                            Path,
                            Individual)
from src.mapf_instance import MAPFInstance
from src.agent import Agents

def repair_length(*,
                  path: Path,
                  i: int,
                  instance: MAPFInstance,
                  w: int):
    """
    Ensures that a path has exactly w positions.

    Longer paths are truncated.
    Shorter paths are extended using A*.
    Remaining positions are filled with wait actions.
    """
    goal = instance.agents[i].goal_pos

    if w < 1:
        raise ValueError("Planning horizon must be positive.")

    if not path:
        raise ValueError("Cannot repair an empty path.")
    
    if len(path) > w:
        path[:] = path[:w]
        return

    if len(path) < w:
        extension = astar(
            instance.agents[i].current_pos,
            goal,
            instance.dist_tables[i],
            instance
        )

        if extension is None:
            raise ValueError(
                f"Cannot extend path from {path[-1]} to {goal}."
            )
        
        path.extend(extension[1:])

    path[:] = path[:w]

    if len(path) < w:
        path.extend([path[-1]] * (w - len(path)))

def repair_individual_length(
        ind: Individual,
        agents: Agents,
        instance: MAPFInstance,
        w: int
):
    if len(ind) != len(agents):
        raise ValueError("Number of paths must match number of agents.")
    for i, path in enumerate(ind):
        repair_length(path=path,
                      i=i,
                      instance=instance,
                      w=w)