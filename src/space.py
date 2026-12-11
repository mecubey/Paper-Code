from mapf_utils import (TILE,
                         Position,
                         ImmutablePositions,
                         get_map_path)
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

        self.field = [[0] * self.width for _ in range(self.height)]

        # useful for tile checking
        self.free_tiles: ImmutablePositions = set()

        # find "map" line
        map_start = lines.index("map") + 1
        grid = lines[map_start:map_start + self.height]

        for x, row_char in enumerate(grid):
            for y, col_char in enumerate(row_char):
                if col_char == "@":
                    self.field[x][y] = TILE.WALL
                    self.free_tiles.add((x, y))

    def inside_field(self, pos: Position):
        return 0 <= pos[0] < self.width and 0 <= pos[1] < self.height

    def on_wall(self, pos: Position):
        return self.tile_type(pos) == TILE.WALL

    def tile_type(self, pos: Position):
        return TILE(self.field[pos[0]][pos[1]])