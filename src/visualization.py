from .mapf_instance import MAPFInstance

def visualize(instance: MAPFInstance):
    """
    Returns an ASCII visualization of the current MAPF instance.

    Symbols:
        .   Free tile
        #   Wall
        ~   Hazard
        A0  Agent 0
        A0~ Agent 0 standing on a hazard
    """
    
    # map agent positions to agents
    agents_at = {}

    for agent in instance.agents:
        agents_at.setdefault(agent.current_pos, []).append(agent)

    # construct grid
    grid = []

    for row in range(instance.space.height):
        grid_row = []

        for col in range(instance.space.width):
            pos = (row, col)

            if pos in agents_at:
                agents = agents_at[pos]

                cell = "+".join(
                    f"A{agent.id}" for agent in agents
                )

                # indicate if an agent is standing on a hazard
                if instance.hazard.on_hazard(pos):
                    cell += "~"

            elif instance.hazard.on_hazard(pos):
                cell = "~"

            elif instance.space.on_wall(pos):
                cell = "#"

            else:
                cell = "."

            grid_row.append(cell)

        grid.append(grid_row)

    # determine cell width for proper alignment
    cell_width = max(
        1,
        max(len(cell) for row in grid for cell in row)
    )

    # format grid
    lines = [
        f"MAPF timestep: {instance.timestep} / {instance.max_timestep}",
        ""
    ]

    # column numbers
    header = "    " + " ".join(
        f"{col:>{cell_width}}"
        for col in range(instance.space.width)
    )

    lines.append(header)

    # grid rows
    for row_idx, row in enumerate(grid):
        formatted_row = " ".join(
            f"{cell:>{cell_width}}"
            for cell in row
        )

        lines.append(f"{row_idx:>3} {formatted_row}")

    # agent information
    lines.append("")
    lines.append("Agents:")

    for agent in instance.agents:
        lines.append(
            f"  A{agent.id}: "
            f"pos={agent.current_pos}, "
            f"goal={agent.goal_pos}, "
            f"damage={agent.damage}, "
            f"freeze={agent.freeze_duration}"
        )

    print("\n".join(lines) + "\n")
