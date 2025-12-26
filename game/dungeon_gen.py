import random
from game.map_system import WorldMap, TileType, MapTile

class DungeonGenerator:
    def __init__(self, difficulty: int, size: int = 20):
        self.difficulty = difficulty
        self.size = size
        self.map_obj = WorldMap(size, size)
        
    def generate(self) -> WorldMap:
        """Generates a dungeon layout."""
        # 0. Clear existing grid
        self.map_obj.grid = []
        
        # 1. Fill with Walls
        for y in range(self.size):
            row = []
            for x in range(self.size):
                row.append(MapTile(TileType.WALL, is_revealed=False))
            self.map_obj.grid.append(row)
            
        # 2. Place Rooms
        rooms = []
        attempts = 0
        max_rooms = 8
        
        while len(rooms) < max_rooms and attempts < 50:
            w = random.randint(3, 6)
            h = random.randint(3, 6)
            x = random.randint(1, self.size - w - 1)
            y = random.randint(1, self.size - h - 1)
            
            new_rect = (x, y, w, h)
            
            # Check overlap
            overlap = False
            for r in rooms:
                if (x < r[0] + r[2] and x + w > r[0] and
                    y < r[1] + r[3] and y + h > r[1]):
                    overlap = True
                    break
            
            if not overlap:
                rooms.append(new_rect)
                self._carve_room(new_rect)
            
            attempts += 1
            
        # 3. Connect Rooms (Corridors)
        for i in range(len(rooms) - 1):
            r1 = rooms[i]
            r2 = rooms[i+1]
            
            # Center points
            c1_x = r1[0] + r1[2] // 2
            c1_y = r1[1] + r1[3] // 2
            c2_x = r2[0] + r2[2] // 2
            c2_y = r2[1] + r2[3] // 2
            
            self._carve_h_tunnel(c1_x, c2_x, c1_y)
            self._carve_v_tunnel(c1_y, c2_y, c2_x)
            
        # 4. Place Features (Start, Boss, Chests)
        if rooms:
            # Start in Room 0
            start_room = rooms[0]
            # No special tile logic for start, just player pos
            
            # Boss in Last Room
            boss_room = rooms[-1]
            bx = boss_room[0] + boss_room[2] // 2
            by = boss_room[1] + boss_room[3] // 2
            self.map_obj.grid[by][bx] = MapTile(TileType.BOSS_LAIR)
            
            # Door to Boss Room?
            # Find connection point (simplified: just random door placement logic later)
            
            # Chests in random other rooms
            for r in rooms[1:-1]:
                if random.random() < 0.5:
                   cx = r[0] + r[2] // 2
                   cy = r[1] + r[3] // 2
                   self.map_obj.grid[cy][cx] = MapTile(TileType.CHEST)
                   
        # Fix grid size overwrite from init? 
        # The WorldMap __init__ calls generate() which fills with random biomes.
        # We manually overwrote self.map_obj.grid logic above BUT:
        # The WorldMap.__init__ creates self.grid then calls generate().
        # In our __init__, we created WorldMap(size, size). It ran generate().
        # Then in THIS generate(), we cleared it (Step 1 self.map_obj.grid = [] logic needed)
        
        return self.map_obj

    def _carve_room(self, rect):
        x, y, w, h = rect
        # Overwrite grid with FLOOR
        # Note: self.map_obj.grid is getting appended in Step 1.
        # But wait, step 1 appends to self.map_obj.grid. 
        # WorldMap.__init__ ALREADY filled it. 
        # So we should clear it first or overwrite.
        
        for i in range(y, y + h):
            for j in range(x, x + w):
                self.map_obj.grid[i][j] = MapTile(TileType.FLOOR)

    def _carve_h_tunnel(self, x1, x2, y):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            if self.map_obj.grid[y][x].type == TileType.WALL:
                self.map_obj.grid[y][x] = MapTile(TileType.FLOOR)

    def _carve_v_tunnel(self, y1, y2, x):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            if self.map_obj.grid[y][x].type == TileType.WALL:
                self.map_obj.grid[y][x] = MapTile(TileType.FLOOR)
