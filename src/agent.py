from .mapf_utils import (Position,
                         ACTION,
                         add_poss,
                         poss_equal,
                         ACT_TO_POS,
                         POS_TO_ACT,
                         BASE_DMG)
from copy import deepcopy
from math import ceil

class Agent:
    def __init__(self, *,
                 id: int,
                 start_pos: Position,
                 goal_pos: Position):
        self.id = id
        self.initial_pos = deepcopy(start_pos)
        self.current_pos = deepcopy(start_pos)
        self.goal_pos = goal_pos

        # hazard attributes
        self.damage = BASE_DMG
        self.freeze_duration = 0

    def freeze(self):
        """
        Freeze duration is calculated as ceil(freeze_duration).
        """
        self.freeze_duration = ceil(self.damage)

    def decay_freeze(self):
        """
        If an agent is stuck for some duration, this method reduces
        that duration by 1. Minimum is always 0.
        """
        self.freeze_duration = max(0, self.freeze_duration-1)

    def move(self, action: ACTION):
        # agent cannot move if they are stuck
        if not self.stuck():
            self.current_pos = add_poss(self.current_pos, ACT_TO_POS[action])

    def stuck(self):
        return self.freeze_duration > 0

    def on_goal(self):
        return poss_equal(self.current_pos, self.goal_pos)

    def pos_to_act(self, next_pos: Position):
        act_as_pos = next_pos-self.current_pos
        if act_as_pos not in ACT_TO_POS:
            raise KeyError(f"Agent {self.id} cannot travel to position {act_as_pos}!")
        return ACT_TO_POS[act_as_pos]

    def reset(self):
        self.damage = BASE_DMG
        self.freeze_duration = 0
        self.current_pos = deepcopy(self.initial_pos)

Agents = list[Agent]