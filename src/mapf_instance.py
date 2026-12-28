from .mapf_utils import (DMG_TYPE,
                         ACTIONS)
from .hazard_config import HazardConfig
from .hazard import Hazard
from .space import Space
from .scene import Scene
from .agent import Agents, Agent
from .distance_table import DistTable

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
                 hazard_seed: int,
                 dmg_type: DMG_TYPE,
                 num_agents: int,
                 space: Space,
                 scene: Scene):
        self.space = space
        self.scene = scene
        self.hazard = Hazard(self.space,
                             hazard_config,
                             dmg_type,
                             hazard_seed)
        self.t: int = 0
        self.max_timestep: int = max_timestep
        self.dist_tables: list[DistTable] = []
        self.agents: Agents = []
        for i in range(num_agents):
            self.agents.append(Agent(
                id=i,
                start_pos=self.scene.all_start_positions[i],
                goal_pos=self.scene.all_goal_positions[i]
            ))   
            self.dist_tables.append(
                DistTable(space, scene.all_goal_positions[i])
            )

        self.num_agents: int = num_agents

    def step(self, actions: ACTIONS):
        """
        Computes one entire simulation step.
        """
        # advance hazard
        self.hazard.step()

        # apply hazard effects
        for agent in self.agents:
            if self.hazard.on_hazard(agent.current_pos):
                agent.damage = self.hazard.calc_inc_dmg(agent.damage)
            else:
                agent.damage = self.hazard.calc_dec_dmg(agent.damage)

            if self.hazard.is_stuck(agent.current_pos):
                agent.freeze()

        for i, action in enumerate(actions):
            self.agents[i].move(action)
            self.agents[i].decay_freeze()

        self.t += 1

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
        return self.t >= self.max_timestep
