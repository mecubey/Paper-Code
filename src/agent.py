from .mapf_utils import (Position,
                         ACTION,
                         add_poss,
                         poss_equal,
                         ACT_TO_POS,
                         BASE_DMG,
                         MAX_DMG)
from copy import deepcopy

class Agent:
    def __init__(self, *,
                 id: int,
                 start_pos: Position,
                 goal_pos: Position,
                 stuck_prob: float):
        self.id = id
        self.initial_pos = deepcopy(start_pos)
        self.current_pos = deepcopy(start_pos)
        self.goal_pos = goal_pos

        # hazard attributes
        self.damage = 0
        self.stuck_duration = 0

        # NOTE: this is a simplifying assumption.
        #       for future work, maybe implement online hazard estimation methods?
        self.stuck_prob = stuck_prob

    def move_agent(self, action: ACTION):
        # decay stuck duration before every action
        # NOTE: this way, even if the agent gets stuck again,
        #       the dmg will always decay by at least 1
        self.stuck_duration = max(0, self.stuck_duration-1)

        # agent cannot move if they are stuck
        if not self.stuck():
            self.current_pos = add_poss(self.current_pos, ACT_TO_POS[action])

    def modify_dmg(self, val: float):
        self.damage += min(MAX_DMG, max(0, val+self.damage))

    def stuck(self):
        return self.stuck_duration > 0

    def on_goal(self):
        return poss_equal(self.current_pos, self.goal_pos)

    def reset(self):
        self.damage = BASE_DMG
        self.stuck_duration = 0
        self.current_pos = deepcopy(self.initial_pos)