from enum import Enum
from dataclasses import dataclass, field
from typing import List, Optional, Tuple
import random

class TileType(Enum):
    PLAINS = "Plains"
    FOREST = "Forest"
    MOUNTAIN = "Mountain"
    DESERT = "Desert"
    SNOW = "Snow"
    SWAMP = "Swamp"
    CITY = "City"
    DUNGEON = "Dungeon"
    RUINS = "Ruins"
    TOWER = "Tower"
    WATER = "Water"
    # Dungeon Specific
    WALL = "Wall"
    FLOOR = "Floor"
    DOOR = "Door"
    DOOR_LOCKED = "Locked Door"
    CHEST = "Chest"
    BOSS_LAIR = "Boss Lair"

TERRAIN_DATA = {
    TileType.PLAINS: {"cost": 1, "encounter_rate": 0.20},
    TileType.FOREST: {"cost": 2, "encounter_rate": 0.50},
    TileType.MOUNTAIN: {"cost": 3, "encounter_rate": 0.70},
    TileType.DESERT: {"cost": 2, "encounter_rate": 0.60},
    TileType.SNOW: {"cost": 3, "encounter_rate": 0.60},
    TileType.SWAMP: {"cost": 4, "encounter_rate": 0.80},
    TileType.CITY: {"cost": 0, "encounter_rate": 0.0},
    TileType.DUNGEON: {"cost": 1, "encounter_rate": 0.0},
    TileType.RUINS: {"cost": 2, "encounter_rate": 0.30},
    TileType.TOWER: {"cost": 1, "encounter_rate": 0.0},
    TileType.WATER: {"cost": 99, "encounter_rate": 0.0},
    # Dungeon
    TileType.WALL: {"cost": 99, "encounter_rate": 0.0},
    TileType.FLOOR: {"cost": 1, "encounter_rate": 0.15},
    TileType.DOOR: {"cost": 1, "encounter_rate": 0.0},
    TileType.DOOR_LOCKED: {"cost": 99, "encounter_rate": 0.0}, # Impassable until opened
    TileType.CHEST: {"cost": 1, "encounter_rate": 0.0},
    TileType.BOSS_LAIR: {"cost": 1, "encounter_rate": 1.0}, # Always Trigger
}

@dataclass
class MapTile:
    type: TileType
    is_revealed: bool = False
    has_enemy: bool = False
    description: str = ""
    # Dungeon Props
    is_locked: bool = False
    key_required: str = None
    loot_claimed: bool = False

    def get_icon(self) -> str:
        if not self.is_revealed:
            return "☁️" # Fog
        
        icons = {
            TileType.PLAINS: "🟩",
            TileType.FOREST: "🌲",
            TileType.MOUNTAIN: "⛰️",
            TileType.DESERT: "🌵",
            TileType.SNOW: "❄️",
            TileType.SWAMP: "🌫️",
            TileType.CITY: "🏰",
            TileType.DUNGEON: "💀",
            TileType.RUINS: "🏛️",
            TileType.TOWER: "🗼",
            TileType.WATER: "💧",
            # Dungeon
            TileType.WALL: "⬛",
            TileType.FLOOR: "⬜",
            TileType.DOOR: "🚪",
            TileType.DOOR_LOCKED: "🔒",
            TileType.CHEST: "📦",
            TileType.BOSS_LAIR: "👹"
        }
        return icons.get(self.type, "❓")

class WorldMap:
    def __init__(self, width: int = 10, height: int = 10):
        self.width = width
        self.height = height
        self.grid: List[List[MapTile]] = []
        self.generate()

    def generate(self):
        """Generates a procedural map with Biomes."""
        self.grid = []
        for y in range(self.height):
            row = []
            
            # Biome Logic (0.0 to 1.0)
            y_pct = y / max(1, self.height - 1)
            
            for x in range(self.width):
                roll = random.random()
                t_type = TileType.PLAINS
                
                # 1. NORTH: Snow (Top 20%)
                if y_pct < 0.20:
                    if roll < 0.70: t_type = TileType.SNOW
                    elif roll < 0.90: t_type = TileType.MOUNTAIN
                    else: t_type = TileType.WATER
                    
                # 2. SOUTH: Desert (Bottom 20%)
                elif y_pct > 0.80:
                    if roll < 0.70: t_type = TileType.DESERT
                    elif roll < 0.90: t_type = TileType.MOUNTAIN
                    else: t_type = TileType.PLAINS

                # 3. TRANSITION / CENTER: Forest/Plains/Swamp
                else:
                    if roll < 0.40: t_type = TileType.PLAINS
                    elif roll < 0.70: t_type = TileType.FOREST
                    elif roll < 0.80: t_type = TileType.MOUNTAIN
                    elif roll < 0.90: t_type = TileType.SWAMP
                    else: t_type = TileType.WATER
                
                # Boundary Walls
                if x == 0 or x == self.width-1 or y == 0 or y == self.height-1:
                    t_type = TileType.WATER
                
                tile = MapTile(type=t_type)
                row.append(tile)
            self.grid.append(row)
        
        # Place Point of Interests
        self._place_poi(TileType.CITY, count=1 + (self.width // 10))
        self._place_poi(TileType.DUNGEON, count=2 + (self.width // 8))
        self._place_poi(TileType.RUINS, count=2 + (self.width // 8))
        self._place_poi(TileType.TOWER, count=1 + (self.width // 10))
        
        # Start revealed at 0,0? No, Find first city
        start_x, start_y = self._find_start()
        if start_x:
            self.reveal_radius(start_x, start_y, 1)
            # return start_x, start_y # Caller needs to handle player pos update?
            # We assume player is placed by GameLoop at a safe spot.

    def _find_start(self):
        """Finds a City or safe spot."""
        for y in range(self.height):
            for x in range(self.width):
                if self.grid[y][x].type == TileType.CITY:
                    return x, y
        return self.width//2, self.height//2 # Fallback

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
