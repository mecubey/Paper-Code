from .mapf_utils import (ACTION,
                         ACTIONS)
from copy import deepcopy
from .mapf_instance import MAPFInstance
import random

def check_valid_actions(actions: ACTIONS, instance: MAPFInstance):
    """
    Checks whether the given joint action is valid.

    Checks:
    - Correct number and type of actions.
    - No movement outside the field.
    - No movement into walls.
    - No vertex collisions.
    - No edge collisions.

    Simulates hazard spreading and agent movement on copies,
    leaving the actual simulation state unchanged.

    Don't use this method in actual experimentation as it is
    computationally expensive due to deepcopying.
    """

    if len(actions) != instance.num_agents:
        raise ValueError(
            f"Expected {instance.num_agents} actions, got {len(actions)}."
        )

    for action in actions:
        if not isinstance(action, ACTION):
            raise ValueError(
                f"Expected action, got {type(action)}."
            )

    # copy hazard while preserving the actual RNG state
    tmp_rng = random.Random()
    tmp_rng.setstate(instance.hazard.rng.getstate())

    tmp_hazard = deepcopy(instance.hazard)
    tmp_hazard.rng = tmp_rng

    # copy agents
    tmp_agents = deepcopy(instance.agents)

    # advance hazard exactly as in step()
    tmp_hazard.step()

    # apply hazard effects exactly as in step()
    for agent in tmp_agents:
        if tmp_hazard.on_hazard(agent.current_pos):
            agent.damage = tmp_hazard.calc_inc_dmg(agent.damage)
        else:
            agent.damage = tmp_hazard.calc_dec_dmg(agent.damage)

        if tmp_hazard.is_stuck(agent.current_pos):
            agent.freeze()

    # store old and new positions
    old_positions = [agent.current_pos for agent in tmp_agents]
    new_positions = []

    for agent, action in zip(tmp_agents, actions):
        agent.move(action)
        agent.decay_freeze()
        new_positions.append(agent.current_pos)

    # check boundaries and walls
    for i, pos in enumerate(new_positions):
        if not instance.space.inside_field(pos):
            raise ValueError(
                f"Agent {i} moves outside the field to {pos}!"
            )

        if instance.space.on_wall(pos):
            raise ValueError(
                f"Agent {i} moves onto a wall tile at {pos}!"
            )

    # check vertex collisions
    if len(set(new_positions)) != len(new_positions):
        for i in range(instance.num_agents):
            for j in range(i + 1, instance.num_agents):
                if new_positions[i] == new_positions[j]:
                    raise ValueError(
                        f"Vertex collision between agents {i} and {j} "
                        f"at {new_positions[i]}!"
                    )

    # check edge collisions (agents swapping positions)
    for i in range(instance.num_agents):
        for j in range(i + 1, instance.num_agents):
            if (old_positions[i] == new_positions[j]
                    and old_positions[j] == new_positions[i]):
                raise ValueError(
                    f"Edge collision between agents {i} and {j}!"
                )

    return None
