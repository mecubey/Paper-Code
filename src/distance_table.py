from collections import deque
from .mapf_utils import Position
from .space import Space

class DistTable:
    """
    Distance table for computing shortest path distances using BFS.

    This class lazily evaluates distances from a goal position to any target
    position on the grid using breadth-first search (BFS). Distances are
    cached for efficient repeated queries.
    """
    def __init__(self, space: Space, goal: Position):
        self.space = space
        self.goal = goal
        self.q = deque([self.goal])

        # distance matrix
        self.table = [
            [float("inf") for _ in range(space.width)]
            for _ in range(space.height)
        ]
        self.table[goal[0]][goal[1]] = 0

    def get(self, target: Position) -> float:
        """
        Get shortest path distance from goal to target.

        Uses lazy BFS evaluation to compute distance on demand. Previously
        computed distances are cached in the table.
        """
        # check valid input
        if not self.space.inside_field(target) or self.space.on_wall(target):
            return float("inf")

        # distance has been known
        if self.table[target[0]][target[1]] < float("inf"):
            return self.table[target[0]][target[1]]

        # BFS with lazy evaluation
        while self.q:
            u = self.q.popleft()
            d = self.table[u[0]][u[1]]

            if u == target:
                return d

            for v in self.space.get_neighbours_at(u):
                if self.table[v[0]][v[1]] == float("inf"):
                    self.table[v[0]][v[1]] = d + 1
                    self.q.append(v)
                    
        return float("inf")
