from enum import Enum
from dataclasses import dataclass, field
from typing import List, Optional, Tuple
import random

class TileType(Enum):
    PLAINS = "Plains"
    FOREST = "Forest"
    MOUNTAIN = "Mountain"
    CITY = "City"
    DUNGEON = "Dungeon"
    WATER = "Water"

TERRAIN_DATA = {
    TileType.PLAINS: {"cost": 1, "encounter_rate": 0.10},
    TileType.FOREST: {"cost": 2, "encounter_rate": 0.30},
    TileType.MOUNTAIN: {"cost": 3, "encounter_rate": 0.40},
    TileType.CITY: {"cost": 0, "encounter_rate": 0.0},
    TileType.DUNGEON: {"cost": 1, "encounter_rate": 0.0}, # Logic handled by UI interact
    TileType.WATER: {"cost": 99, "encounter_rate": 0.0}
}

@dataclass
class MapTile:
    type: TileType
    is_revealed: bool = False
    has_enemy: bool = False
    description: str = ""

    def get_icon(self) -> str:
        if not self.is_revealed:
            return "☁️" # Fog
        
        icons = {
            TileType.PLAINS: "🟩",
            TileType.FOREST: "🌲",
            TileType.MOUNTAIN: "⛰️",
            TileType.CITY: "🏰",
            TileType.DUNGEON: "💀",
            TileType.WATER: "💧"
        }
        return icons.get(self.type, "❓")

class WorldMap:
    def __init__(self, width: int = 10, height: int = 10):
        self.width = width
        self.height = height
        self.grid: List[List[MapTile]] = []
        self.generate()

    def generate(self):
        """Generates a procedural map."""
        self.grid = []
        for y in range(self.height):
            row = []
            for x in range(self.width):
                # Basic Noise / Weights
                roll = random.random()
                if roll < 0.60: t_type = TileType.PLAINS
                elif roll < 0.85: t_type = TileType.FOREST
                elif roll < 0.95: t_type = TileType.MOUNTAIN
                else: t_type = TileType.WATER
                
                tile = MapTile(type=t_type)
                row.append(tile)
            self.grid.append(row)
        
        # Place Point of Interests (Guarantee at least 1 City and Dungeon)
        self._place_poi(TileType.CITY, count=1)
        self._place_poi(TileType.DUNGEON, count=2)
        
        # Start revealed at 0,0 (assume safe)
        self.grid[0][0].type = TileType.CITY
        self.reveal_radius(0, 0, 1)

    def _place_poi(self, type: TileType, count: int):
        placed = 0
        attempts = 0
        while placed < count and attempts < 100:
            rx = random.randint(0, self.width-1)
            ry = random.randint(0, self.height-1)
            if self.grid[ry][rx].type not in [TileType.CITY, TileType.DUNGEON]:
                self.grid[ry][rx].type = type
                placed += 1
            attempts += 1

    def get_tile(self, x: int, y: int) -> Optional[MapTile]:
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y][x]
        return None

    def reveal_radius(self, center_x: int, center_y: int, radius: int = 1):
        """Reveals tiles around a center."""
        for y in range(center_y - radius, center_y + radius + 1):
            for x in range(center_x - radius, center_x + radius + 1):
                tile = self.get_tile(x, y)
                if tile:
                    tile.is_revealed = True

    def to_matrix(self) -> List[List[str]]:
        """Returns a string matrix for UI rendering."""
        return [[cell.get_icon() for cell in row] for row in self.grid]

    def to_dict(self) -> dict:
        return {
            "width": self.width,
            "height": self.height,
            "grid": [[{
                "type": tile.type.value,
                "is_revealed": tile.is_revealed,
                "has_enemy": tile.has_enemy
            } for tile in row] for row in self.grid]
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'WorldMap':
        m = cls(data['width'], data['height'])
        # Reconstruct grid
        grid_data = data['grid']
        new_grid = []
        for r_idx, row_data in enumerate(grid_data):
            new_row = []
            for c_idx, cell_data in enumerate(row_data):
                tile = MapTile(
                    type=TileType(cell_data['type']), 
                    is_revealed=cell_data['is_revealed'],
                    has_enemy=cell_data.get('has_enemy', False)
                )
                new_row.append(tile)
            new_grid.append(new_row)
        m.grid = new_grid
        return m
