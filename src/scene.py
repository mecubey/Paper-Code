from .mapf_utils import (Position,
                         Positions,
                         get_scenario_path)

class Scene:
    """
    A scene file contains a list of each agent and its'...
        - start position
        - goal position
        - optimal path length (in an 8-connected grid)
            - this is irrelevant for us!
    Therefore, the number of lines equals the number of agents.
    """
    def __init__(self, name: str) -> None:
        path = get_scenario_path(name)
        self.all_start_positions: list[Positions] = []
        self.all_goal_positions: list[Positions] = []
        self.max_num_agents: int = 0

        # read scenario file
        with path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()

                if not line or line.startswith("version"):
                    continue

                parts = line.split()

                start: Position = (int(parts[5]), int(parts[4]))
                goal: Position = (int(parts[7]), int(parts[6]))

                self.all_start_positions.append(start)
                self.all_goal_positions.append(goal)
        self.max_num_agents = len(self.all_start_positions)