from enum import Enum
from pathlib import Path
import random

# GENERAL
BASE_DIR = Path(__file__).resolve().parent.parent
SCENE_DIR = BASE_DIR / "scenes"
HAZARD_CONFIGS = BASE_DIR / "configs" / "hazard_configs.yaml"
MAX_NUM_SCENES = 25
MAPS_DIR = BASE_DIR / "maps"

def get_map_path(map_name: str) -> Path:
    path = MAPS_DIR / f"{map_name}.map"

    if not path.exists():
        raise FileNotFoundError(f"Map not found: {map_name}")

    return path

def get_scenario_path(scene_name: str) -> Path:
    map_name, scenetype, scene_id = scene_name.rsplit("-", 2)
    path = SCENE_DIR / f"{map_name}/scen-{scenetype}/{map_name}-{scenetype}-{scene_id}.scen"

    if not path.exists():
        raise FileNotFoundError(f"Scenario not found: {scene_name}")

    return path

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
def add_poss(pos1: Position, pos2: Position):
    return (pos1[0]+pos2[0], pos1[1]+pos2[1])

def poss_equal(pos1: Position, pos2: Position):
    return pos1[0] == pos2[0] and pos1[1] == pos2[1]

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