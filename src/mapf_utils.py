from dataclasses import dataclass
from enum import Enum
from pathlib import Path as LibPath

# GENERAL
BASE_DIR = LibPath(__file__).resolve().parent.parent
SCENE_DIR = BASE_DIR / "scenes"
HAZARD_CONFIGS = BASE_DIR / "configs" / "hazard_configs.yaml"
MAX_NUM_SCENES = 25
MAPS_DIR = BASE_DIR / "maps"

def get_map_path(map_name: str) -> LibPath:
    path = MAPS_DIR / f"{map_name}.map"

    if not path.exists():
        raise FileNotFoundError(f"Map not found: {map_name}")

    return path

def get_scenario_path(scene_name: str) -> LibPath:
    map_name, scenetype, scene_id = scene_name.rsplit("-", 2)
    path = SCENE_DIR / f"{map_name}/scen-{scenetype}/{map_name}-{scenetype}-{scene_id}.scen"

    if not path.exists():
        raise FileNotFoundError(f"Scenario not found: {scene_name}")

    return path

@dataclass(frozen=True)
class Interval:
    start: int
    end: int

    def contains(self, t: int) -> bool:
        return self.start <= t <= self.end

# SPACE
class TILE(Enum):
    FREE = 0
    WALL = 1
    AGENT = 2
    HAZARD = 3

# HAZARD
BASE_DMG = 0
MAX_DMG = 10

class DMG_TYPE(Enum):
    LINEAR = 1
    EXPONENTIAL = 2

# POSITION
Position = tuple[int, int]
Path = list[Position]
Individual = list[Path]
Population = list[Individual]

def individual_to_actions(individual: Individual, w: int):
    """
    Convert an individual (one path per agent) into
    one action sequence per agent.

    Paths are assumed to start at the agents' current positions.
    """
    action_sequences: list[ACTIONS] = []

    for path in individual:
        if not path:
            raise ValueError("An agent path cannot be empty.")

        actions: ACTIONS = []

        for t in range(w):
            current = position_at(path, t)
            next_pos = position_at(path, t + 1)

            delta = add_poss(next_pos, neg_pos(current))

            if delta not in POS_TO_ACT:
                raise ValueError(f"Invalid path transition: {current} -> {next_pos}")

            actions.append(POS_TO_ACT[delta])

        action_sequences.append(actions)

    return action_sequences

def add_poss(pos1: Position, pos2: Position):
    return (pos1[0]+pos2[0], pos1[1]+pos2[1])

def neg_pos(pos: Position):
    return (-pos[0], -pos[1])

def poss_equal(pos1: Position, pos2: Position):
    return pos1[0] == pos2[0] and pos1[1] == pos2[1]

def position_at(path: Path, t: int) -> Position:
    return path[min(t, len(path) - 1)]

def manhattan_distance(a: Position, b: Position) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

# ACTIONS
class ACTION(Enum):
    UP = 0
    RIGHT = 1
    DOWN = 2
    LEFT = 3
    STAY = 4

ACTIONS = list[ACTION]

ACT_TO_POS = {
    ACTION.UP: (-1, 0),
    ACTION.DOWN: (1, 0),
    ACTION.LEFT: (0, -1),
    ACTION.RIGHT: (0, 1),
    ACTION.STAY: (0, 0)
}

POS_TO_ACT = {
    (-1, 0): ACTION.UP,
    (1, 0): ACTION.DOWN,
    (0, -1): ACTION.LEFT,
    (0, 1): ACTION.RIGHT,
    (0, 0): ACTION.STAY
}