from .space import Space
from .hazard_config import HazardConfig
from .mapf_utils import (Position,
                         Positions,
                         rng,
                         TILE)
from copy import deepcopy

class Hazard:
    def __init__(self, space: Space, config: HazardConfig, dmg_type: str):
        self.hazard_space = deepcopy(space)
        self.config = config
        self.occupied_tiles: Positions = set()
        self.fronts: list[Positions] = []
        self.spread_progress = 0
        self.stable_progress = 0
        self.dmg_type = dmg_type

    def step(self):
        # only one hazard at a time can spread
        if len(self.occupied_tiles) == 0:
            self.spawn()

        done_spreading = self.spread_progress >= self.config.growth_time

        if not done_spreading:
            self.spread()
            self.spread_progress += 1
            return

        # we finished spreading, so now we stabilize (hazard stands still for t timesteps)
        done_stable = self.stable_progress >= self.config.stable_time
        
        if done_stable:
            last_front = self.fronts.pop()
            for pos in last_front:
                self.hazard_space.set_tile(pos, TILE.FREE)

            self.occupied_tiles.difference_update(last_front)

            if len(self.occupied_tiles) == 0:
                self.reset()

        self.stable_progress += 1

    def spread(self):
        """
        Each hazardous tile gets its own, independent chance to spread.
        """
        assert len(self.occupied_tiles) > 0
        newly_occupied_tiles: Positions = set()
        for pos in self.occupied_tiles:
            neighbours = self.hazard_space.get_neighbours_at(pos)
            for action, neighbour in neighbours:
                if self.on_hazard(neighbour):
                    continue
                if rng.random > self.config.dir_spread_probs[action.value]:
                    continue
                newly_occupied_tiles.add(neighbour)
                self.hazard_space.set_tile(neighbour, TILE.HAZARD)
        self.occupied_tiles.update(newly_occupied_tiles)
        self.fronts.append(newly_occupied_tiles)

    def spawn(self):
        if rng.random() > self.config.spawn_prob:
            return

        spawn_pos: Position = rng.choice(self.hazard_space.free_tiles)
        self.fronts.append(set([spawn_pos]))
        self.hazard_space.set_tile(spawn_pos, TILE.HAZARD)

    def reset(self):
        self.occupied_tiles.clear()
        self.fronts.clear()
        self.spread_progress = 0
        self.stable_progress = 0

    def on_hazard(self, pos: Position):
        return self.hazard_space.get_tile(pos) == TILE.HAZARD
