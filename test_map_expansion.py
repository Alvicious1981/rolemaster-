import unittest
from game.map_system import WorldMap, TileType

class TestMapExpansion(unittest.TestCase):
    def test_biomes_generation(self):
        # Create a large map
        w, h = 20, 20
        world = WorldMap(w, h)
        
        # Check Top Rows for Snow scale
        snow_count = 0
        for y in range(3): # Top 3 rows (approx 15%)
            for x in range(w):
                if world.grid[y][x].type == TileType.SNOW:
                    snow_count += 1
        
        # Check Bottom Rows for Desert scale
        desert_count = 0
        for y in range(h-3, h): # Bottom 3 rows
            for x in range(w):
                if world.grid[y][x].type == TileType.DESERT:
                    desert_count += 1
                    
        print(f"Snow Tiles (Top): {snow_count}")
        print(f"Desert Tiles (Bottom): {desert_count}")
        
        # We expect *some* snow/desert given the logic (20% band)
        self.assertGreater(snow_count, 0, "Should have Snow in North")
        self.assertGreater(desert_count, 0, "Should have Desert in South")

    def test_poi_placement(self):
        w, h = 50, 50
        world = WorldMap(w, h)
        
        counts = {t: 0 for t in TileType}
        for row in world.grid:
            for tile in row:
                counts[tile.type] += 1
        
        print("Tile Counts:", {k.name: v for k, v in counts.items() if v > 0})
        
        self.assertGreaterEqual(counts[TileType.RUINS], 2, "Should have Ruins")
        self.assertGreaterEqual(counts[TileType.TOWER], 1, "Should have Towers")
        self.assertGreaterEqual(counts[TileType.CITY], 1, "Should have Cities")

if __name__ == '__main__':
    unittest.main()
