from enum import Enum
from pathlib import Path
from pprint import pprint # NOTE: just for testing purposes. remove later!
import numpy as np


# GENERAL
seed = 0
RNG = np.random.default_rng(seed)

BASE_DIR = Path(__file__).resolve().parent.parent

HAZARD_CONFIGS = BASE_DIR / "configs" / "hazard_configs.yaml"

MAPS_DIR = BASE_DIR / "maps"
def get_map_path(map_name: str) -> Path:
    path = MAPS_DIR / f"{map_name}.map"

    if not path.exists():
        raise FileNotFoundError(f"Map not found: {map_name}")

    return path

# SPACE
class TILE(Enum):
    FREE = 0,
    WALL = 1,
    AGENT = 2,
    HAZARD = 3,
    AGENT_HAZARD = 4 # agent AND hazard on same tile

# HAZARD
BASE_DMG = 0
MAX_DMG = 10

# POSITION
Position = tuple[int, int]
MutablePositions = list[Position]
ImmutablePositions = set[Position]
def add_poss(pos1: Position, pos2: Position):
    return (pos1[0]+pos2[0], pos1[1]+pos2[1])

def poss_equal(pos1: Position, pos2: Position):
    return pos1[0] == pos2[0] and pos1[1] == pos2[1]

# ACTIONS
class ACTION(Enum):
    UP = 1
    DOWN = 2
    LEFT = 3
    RIGHT = 4
    STAY = 5

ACT_TO_POS = {
    ACTION.UP: (0, -1),
    ACTION.DOWN: (0, 1),
    ACTION.LEFT: (-1, 0),
    ACTION.RIGHT: (1, 0),
    ACTION.STAY: (0, 0)
}