from src.mapf_instance import MAPFInstance
from src.mapf_utils import (manhattan_distance,
                            Position,
                            Path)
import heapq

def astar(start: Position, goal: Position, instance: MAPFInstance):
    open_set: list[tuple[float, Position]] = []
    heapq.heappush(open_set, (manhattan_distance(start, goal), start))

    came_from: dict[Position, Position] = {}

    g_score = {start: 0}

    while open_set:

        _, current = heapq.heappop(open_set)

        if current == goal:
            path: Path = [current]

            while current in came_from:
                current = came_from[current]
                path.append(current)

            return path[::-1]

        for _, neighbor in instance.space.get_neighbours_at(current):

            tentative_g = g_score[current] + 1

            if tentative_g < g_score.get(neighbor, float("inf")):

                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f_score = tentative_g + manhattan_distance(neighbor, goal)

                heapq.heappush(
                    open_set,
                    (f_score, neighbor)
                )

    return None