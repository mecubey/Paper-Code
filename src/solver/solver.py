from src.mapf_instance import MAPFInstance
from src.mapf_utils import (ACTION,
                            ACTIONS)
import random

class Solver:
    def __init__(self, instance: MAPFInstance, seed: int):
        self.instance = instance
        self.seed = seed

    def compute_actions(self) -> ACTIONS:
        # Additional files needed by the algorithm
        # should go into src/algorithm/.
        # Default: random action selection
        rng = random.Random(self.seed)
        return [ACTION.STAY for _ in range(self.instance.num_agents)]
