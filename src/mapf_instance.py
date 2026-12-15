from .mapf_utils import (DMG_TYPE,
                         ACTIONS)
from .hazard_config import HazardConfig
from .hazard import Hazard
from .space import Space
from .scene import Scene
from .agent import Agents, Agent
from copy import deepcopy
import random

class MAPFInstance:
    """
    We extend the definition of classical MAPF <G, S, E>
    with a hazard model H.

    Definitions:
    - G ^= space in which agents move
    - S ^= start positions for each agent
    - E ^= end positions for each agent
    - H ^= hazard model
    """
    def __init__(self, *,
                 max_timestep: int,
                 hazard_config: HazardConfig,
                 dmg_type: DMG_TYPE,
                 num_agents: int,
                 space: Space,
                 scene: Scene):
        self.space = space
        self.hazard = Hazard(self.space, hazard_config, dmg_type)
        self.timestep: int = 0
        self.max_timestep: int = max_timestep
        
        self.agents: Agents = []
        for i in range(num_agents):
            self.agents.append(Agent(id=i,
                                     start_pos=scene.all_start_positions[i],
                                     goal_pos=scene.all_goal_positions[i]))        
        
        self.num_agents: int = num_agents
        self.scene = scene

    def step(self, actions: ACTIONS, check_for_valid_actions = False):
        """
        Computes one entire simulation step.
        """
        if check_for_valid_actions:
            self.check_valid_actions(actions)

        # first, we advance the hazard
        self.hazard.step()

        for agent in self.agents:
            # then, decay the freeze time if agents are frozen
            agent.decay_freeze()

            # if agent, after moving, is on dmg tile, it is damaged.
            # otherwise, the damage decays.
            if self.hazard.on_hazard(agent.current_pos):
                agent.damage = self.hazard.calc_inc_dmg(agent.damage)
            else:
                agent.damage = self.hazard.calc_dec_dmg(agent.damage)

            # finally, check if agents get stuck
            if self.hazard.is_stuck(agent.current_pos):
                agent.freeze()

        for i, action in enumerate(actions):
            self.agents[i].move(action)

        self.timestep += 1

    def check_valid_actions(self, actions: ACTIONS):
        """
        Check whether or not the given set of actions is valid
        for the current state of the MAPF isntance.

        As this is quite computationally expensive (deepcopying & quadratic complexity), avoid
        using this method in actual experimentation.
        """
        # make sure we do not influence the actual rng
        tmp_rng = random.Random()
        tmp_rng.setstate(self.hazard.rng.getstate())

        tmp_hazard = deepcopy(self.hazard)
        tmp_hazard.rng = tmp_rng
        tmp_agents = deepcopy(self.agents)

        tmp_hazard.step()

        for agent in tmp_agents:
            agent.decay_freeze()

            if tmp_hazard.on_hazard(agent.current_pos):
                agent.damage = tmp_hazard.calc_inc_dmg(agent.damage)
            else:
                agent.damage = tmp_hazard.calc_dec_dmg(agent.damage)

            # finally, check if agents gets stuck
            if tmp_hazard.is_stuck(agent.current_pos):
                agent.freeze()

        for i, action in enumerate(actions):
            tmp_agents[i].move(action)

        for agent in tmp_agents:
            # check out-of-map position
            if not self.space.inside_field(agent.current_pos):
                return False

            # check if agent is on a tile with other agents
            for o_agent in tmp_agents:
                if o_agent.id == agent.id:
                    continue
                if o_agent.current_pos == agent.current_pos:
                    return False

        return True

    def move_all_agents(self, actions: ACTIONS):
        for i, agent in enumerate(self.agents):
            agent.move(actions[i])

    def finished(self):
        """
        Check whether the instance has reached a terminal state.
        """
        return self.succeeded() or self.max_timestep_reached()

    def succeeded(self):
        """
        Check whether all agents have reached their goals.
        """
        num_agents_on_goal: int = 0
        for agent in self.agents:
            num_agents_on_goal += agent.on_goal()
        return num_agents_on_goal == self.num_agents
    
    def max_timestep_reached(self) -> bool:
        return self.timestep >= self.max_timestep