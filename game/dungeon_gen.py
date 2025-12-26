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
            
            # Place Locked Door at entrance of Boss Room?
            # Simplified: Randomly pick a neighbor of BOSS_LAIR specific tile? 
            # Or just randomly turn a floor tile near boss into Locked Door?
            # Better: Find the corridor connecting to Boss Room. 
            # Too complex for BSP simple grid.
            # Lazy approach: Make the Boss Tile itself "Locked" effectively or adjacent.
            # Let's place a LOCKED DOOR 1 step away from boss?
            # Direction? 
            # Let's just place it on the Boss Tile "is_locked=True"?
            # No, TileType.DOOR_LOCKED is a tile you stand ON (or engage with).
            # Let's turn one random floor in Boss Room into BOSS_LAIR (done)
            # And pick another room to have the KEY.
            
            # Key Room (Random room that isn't Start or Boss)
            if len(rooms) > 2:
                key_room_idx = random.randint(1, len(rooms) - 2)
                key_room = rooms[key_room_idx]
                kx = key_room[0] + key_room[2] // 2
                ky = key_room[1] + key_room[3] // 2
                # We need a generic "Interactive" tile or just Chest?
                # Let's use CHEST but special property?
                # Or just put key in chest logic in app.py.
                # Let's say MapTile have 'key_required' prop?
                # No, map tile has 'loot_claimed'.
                # We need to know THIS chest has the key.
                self.map_obj.grid[ky][kx] = MapTile(TileType.CHEST, description="Gold Chest")
                # We don't have a specific "Contains Key" field on Tile.
                # We'll rely on global flag "dungeon_key_found" in gamestate?
                # Or randomize chest loot when opened.
            
            # Locked Door Placement
            # For now, let's make the Boss Room entrance locked.
            # Actually, to make it simple gameplay:
            # You cannot enter BOSS_LAIR tile without Key.
            # So Boss Lair tile IS the locked check.
            self.map_obj.grid[by][bx].is_locked = True
            self.map_obj.grid[by][bx].key_required = "Boss Key"
            
            # Chests in random other rooms (excluding key room if specific?)
            for r in rooms[1:-1]:
                if random.random() < 0.4:
                   cx = r[0] + r[2] // 2
                   cy = r[1] + r[3] // 2
                   if self.map_obj.grid[cy][cx].type not in [TileType.BOSS_LAIR, TileType.CHEST]:
                       self.map_obj.grid[cy][cx] = MapTile(TileType.CHEST)
                   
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
