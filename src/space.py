from .mapf_utils import (TILE,
                         Position,
                         ACTION,
                         get_map_path,
                         add_poss,
                         ACT_TO_POS)
from pathlib import Path

class Space:
    def __init__(self, name: str):
        # we load maps that are stored in a folder /maps
        # it follows the format of Nathan Sturtevant's Moving AI Lab.
        # reference: https://movingai.com/benchmarks/mapf/index.html

        self.name = name
        path = Path(get_map_path(name))
        lines: list[str] = []
        with path.open("r", encoding="utf-8") as f:
            lines = [line.rstrip("\n") for line in f]

        self.height = int(lines[1].split()[1])
        self.width = int(lines[2].split()[1])

        self.field = [[TILE.FREE] * self.width for _ in range(self.height)]

        # useful for tile checking
        self.free_tiles: Path = []

        # find "map" line
        map_start = lines.index("map") + 1
        grid = lines[map_start:map_start + self.height]

        for x, row_char in enumerate(grid):
            for y, col_char in enumerate(row_char):
                if col_char == "@":
                    self.field[x][y] = TILE.WALL
                else:
                    self.free_tiles.append((x, y))

    def set_tile(self, pos: Position, type: TILE):
        self.field[pos[0]][pos[1]] = type

    def get_tile(self, pos: Position):
        return self.field[pos[0]][pos[1]]

    def inside_field(self, pos: Position):
        return 0 <= pos[0] < self.height and 0 <= pos[1] < self.width

    def on_wall(self, pos: Position):
        return self.get_tile(pos) == TILE.WALL


    def get_neighbours_from_actions(self, pos: Position):
        """
        Returns a set of (action, new_position) tuples where each tuple
        indicates to what new position it'd result in if "action"
        was taken at "pos".
        """
        neighbours: list[tuple[ACTION, Position]] = []
        for act in ACTION:
            if act == ACTION.STAY:
                continue
            new_pos: Position = add_poss(pos, ACT_TO_POS[act])
            if self.inside_field(new_pos) and not self.on_wall(new_pos):
                neighbours.append((act, new_pos))
        return neighbours
    
    def get_neighbours_at(self, pos: Position):
        neighbours: list[Position] = []
        for act in ACTION:
            if act == ACTION.STAY:
                continue
            new_pos: Position = add_poss(pos, ACT_TO_POS[act])
            if self.inside_field(new_pos) and not self.on_wall(new_pos):
                neighbours.append(new_pos)
        return neighbours