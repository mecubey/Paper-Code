from .mapf_utils import (add_poss,
                         ACT_TO_POS,
                         DMG_TYPE,
                         ACTIONS)
from .hazard_config import HazardConfig
from .hazard import Hazard
from .space import Space
from .scene import Scene
from .agent import Agents, Agent
from .visualization import visualize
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

        self.resolve_movements(actions)

        for agent in self.agents:
            agent.decay_freeze()

        self.t += 1

    def multi_step(self, actions: list[ACTIONS], vis_env: bool = False):
        for t in range(len(actions[0])):
            joint_action = [agent_actions[t] for agent_actions in actions]
            self.step(joint_action)
            if vis_env:
                visualize(self)
                input()

            if self.finished():
                break

    def resolve_movements(self, actions: ACTIONS):
        if len(actions) != self.num_agents:
            raise ValueError("Number of actions must match number of agents.")

        current = [agent.current_pos for agent in self.agents]

        proposed = [
            pos if agent.stuck() else add_poss(pos, ACT_TO_POS[action])
            for agent, pos, action in zip(self.agents, current, actions)
        ]

        rejected = set()

        # reject invalid moves
        for i, pos in enumerate(proposed):
            if not self.space.inside_field(pos) or self.space.on_wall(pos):
                rejected.add(i)

        # reject vertex collisions and swaps
        for i in range(self.num_agents):
            for j in range(i + 1, self.num_agents):
                if proposed[i] == proposed[j]:
                    rejected.update((i, j))
                elif proposed[i] == current[j] and proposed[j] == current[i]:
                    rejected.update((i, j))

        # reject moves into positions occupied by agents that stay
        while True:
            newly_rejected = {
                i for i in range(self.num_agents)
                if i not in rejected
                and any(
                    proposed[i] == current[j]
                    for j in rejected
                )
            }

            if not newly_rejected:
                break

            rejected.update(newly_rejected)

        # apply movements
        for i, agent in enumerate(self.agents):
            agent.current_pos = current[i] if i in rejected else proposed[i]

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
