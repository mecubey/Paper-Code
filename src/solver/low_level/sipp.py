import heapq
from dataclasses import dataclass
from itertools import count
from src.mapf_utils import (Position,
                            Path,
                            Interval)
from src.mapf_instance import MAPFInstance

@dataclass(frozen=True)
class SIPPNode:
    position: Position
    interval: Interval

@dataclass
class SearchState:
    node: SIPPNode
    arrival_time: int
    parent: SearchState|None = None

def get_pos(path: Path, 
            t: int) -> Position:
    # NOTE: Each path starts at at current_t.
    #       So everything is relative to current_t.
    #       If we check t=0 here, we are actually checking t+current_t.
    return path[min(t, len(path) - 1)]

def get_interval_at_time(intervals: list[Interval],
                         timestep: int) -> Interval | None:
    for interval in intervals:
        if interval.start <= timestep <= interval.end:
            return interval

    return None

def get_occupied_timesteps(pos: Position,
                           obstacles: list[Path],
                           cur_t: int, max_t: int) -> list[int]:
    occupied_timesteps: set[int] = set()

    for obstacle_path in obstacles:
        # the path starts at cur_t
        for i, obstacle_pos in enumerate(obstacle_path):
            absolute_t = cur_t + i

            if absolute_t > max_t:
                break

            if obstacle_pos == pos:
                occupied_timesteps.add(absolute_t)

        # obstacles remain at their final position forever
        final_t = cur_t + len(obstacle_path) - 1

        if obstacle_path[-1] == pos:
            occupied_timesteps.update(
                range(final_t, max_t + 1)
            )

    return sorted(occupied_timesteps)

def get_safe_intervals(pos: Position,
                       cur_t: int, max_t: int,
                       obstacles: list[Path]) -> list[Interval]:
    """
    Returns safe intervals for a position.

    All times are absolute timesteps.
    Both interval boundaries are inclusive.
    """ 
    occupied_timesteps: set[int] = get_occupied_timesteps(
        pos, obstacles, cur_t, max_t
    )

    safe_intervals = []
    interval_start = cur_t

    for t in occupied_timesteps:
        # ignore timesteps outside our planning horizon
        if t < cur_t:
            continue

        if t > max_t:
            break

        # there are safe timesteps before this occupied timestep
        if interval_start < t:
            safe_intervals.append(
                Interval(interval_start, t - 1)
            )

        # the next possible safe interval starts after t
        interval_start = t + 1

    # add the remaining safe interval
    if interval_start <= max_t:
        safe_intervals.append(
            Interval(interval_start, max_t)
        )

    return safe_intervals

def has_edge_collision(from_pos: Position,
                       to_pos: Position,
                       arrival_time: int,
                       obstacles: list[Path],
                       current_timestep: int) -> bool:
    """
    Checks whether an obstacle traverses the opposite edge
    during the same transition.

    arrival_time is absolute.
    """
    relative_t = arrival_time - current_timestep

    for obstacle_path in obstacles:
        if not obstacle_path:
            continue

        obstacle_previous = get_pos(obstacle_path, relative_t - 1)
        obstacle_current = get_pos(obstacle_path, relative_t)

        if (
            obstacle_previous == to_pos
            and obstacle_current == from_pos
        ):
            return True

    return False

def get_successors(current: SearchState,
                   obstacles: list[Path],
                   current_timestep: int,
                   instance: MAPFInstance) -> list[SearchState]:
    successors = []
    current_pos = current.node.position
    current_interval = current.node.interval

    max_t = instance.max_timestep

    for _, neighbour in instance.space.get_neighbours_at(current_pos):
        # get the safe intervals of the neighbouring position
        neighbour_intervals = get_safe_intervals(
            neighbour,
            current_timestep,
            max_t,
            obstacles
        )

        for interval in neighbour_intervals:
            # earliest possible arrival:
            # we need at least one timestep to move
            earliest_arrival = current.arrival_time + 1

            # we can wait at the current position,
            # but cannot leave after its safe interval ends
            earliest_arrival = max(
                earliest_arrival,
                interval.start
            )

            latest_arrival = min(
                interval.end,
                current_interval.end + 1
            )

            # try possible arrival times
            for arrival_time in range(
                earliest_arrival,
                latest_arrival + 1
            ):
                # check for an edge-swap collision
                if has_edge_collision(
                    current_pos,
                    neighbour,
                    arrival_time,
                    obstacles,
                    current_timestep
                ):
                    continue

                # we found the earliest feasible arrival
                # in this destination safe interval
                successor = SearchState(
                    node=SIPPNode(
                        position=neighbour,
                        interval=interval
                    ),
                    arrival_time=arrival_time,
                    parent=current
                )

                successors.append(successor)
                break

    return successors

def reconstruct_path(state: SearchState) -> Path:
    states: list[SearchState] = []

    while state is not None:
        states.append(state)
        state = state.parent

    states.reverse()

    path = [states[0].node.position]

    for previous, current in zip(states, states[1:]):
        wait_steps = current.arrival_time - previous.arrival_time

        path.extend(
            [previous.node.position] * (wait_steps - 1)
        )
        path.append(current.node.position)

    return path

def sipp(i: int,
         obstacles: list[Path],
         instance: MAPFInstance) -> Path:
    max_t = instance.max_timestep
    start = instance.agents[i].current_pos
    goal = instance.agents[i].goal_pos
    dist_table = instance.dist_tables[i]

    start_intervals = get_safe_intervals(
        start, instance.t, max_t, obstacles
    )

    start_interval = get_interval_at_time(
        start_intervals, instance.t
    )

    if start_interval is None:
        return []

    start_state = SearchState(
        node=SIPPNode(start, start_interval),
        arrival_time=instance.t
    )

    open_list: list[tuple[int, int, SearchState]] = []
    counter = count()

    heapq.heappush(
        open_list,
        (
            start_state.arrival_time + dist_table.get(start),
            next(counter),
            start_state
        )
    )

    # earliest arrival time for each SIPP node
    best_arrival = {
        start_state.node: instance.t
    }

    while open_list:
        _, _, current = heapq.heappop(open_list)

        # ignore outdated states
        if current.arrival_time > best_arrival.get(
            current.node, float("inf")
        ):
            continue

        # goal reached
        if current.node.position == goal:
            return reconstruct_path(current)

        for successor in get_successors(
            current,
            obstacles,
            instance.t,
            instance
        ):

            node = successor.node

            if successor.arrival_time >= best_arrival.get(
                node, float("inf")
            ):
                continue

            best_arrival[node] = successor.arrival_time

            priority = (
                successor.arrival_time +
                dist_table.get(node.Position)
            )

            heapq.heappush(
                open_list,
                (priority, next(counter), successor)
            )

    return []
