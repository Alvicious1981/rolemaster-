import unittest
from game.map_system import WorldMap, TileType, MapTile
from game.models import GameState

class TestMap(unittest.TestCase):
    def test_generation(self):
        m = WorldMap(10, 10)
        self.assertEqual(len(m.grid), 10)
        self.assertEqual(len(m.grid[0]), 10)
        
        # Check POIs
        cities = sum(1 for row in m.grid for t in row if t.type == TileType.CITY)
        dungeons = sum(1 for row in m.grid for t in row if t.type == TileType.DUNGEON)
        
        self.assertGreaterEqual(cities, 1)
        self.assertGreaterEqual(dungeons, 2)
        
    def test_movement_logic(self):
        m = WorldMap(5, 5)
        # 0,0 is City and Revealed
        self.assertTrue(m.get_tile(0,0).is_revealed)
        self.assertEqual(m.get_tile(0,0).type, TileType.CITY)
        
        # Fog check
        self.assertFalse(m.get_tile(4,4).is_revealed)
        
        # Reveal radius
        m.reveal_radius(2, 2, 1)
        # 2,2 should be revealed, and neighbors
        self.assertTrue(m.get_tile(2,2).is_revealed)
        self.assertTrue(m.get_tile(1,2).is_revealed)
        self.assertTrue(m.get_tile(3,2).is_revealed)
        
    def test_serialization(self):
        m = WorldMap(5, 5)
        m.reveal_radius(2, 2, 0)
        
        data = m.to_dict()
        m2 = WorldMap.from_dict(data)
        
        self.assertEqual(m.width, m2.width)
        self.assertEqual(m.grid[2][2].is_revealed, m2.grid[2][2].is_revealed)

if __name__ == '__main__':
    unittest.main()
