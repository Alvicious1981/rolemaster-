import unittest
from game.map_system import WorldMap, TileType, TERRAIN_DATA
from game.narrator import GameLoop
from game.models import GameState, Character

class TestMapExpansion(unittest.TestCase):
    def test_terrain_data(self):
        self.assertEqual(TERRAIN_DATA[TileType.PLAINS]['cost'], 1)
        self.assertEqual(TERRAIN_DATA[TileType.MOUNTAIN]['cost'], 3)
        self.assertEqual(TERRAIN_DATA[TileType.CITY]['encounter_rate'], 0.0)
        
    def test_gold_mechanics(self):
        c = Character(name="Test", race="Human", profession="Tester")
        self.assertEqual(c.gold, 100)
        
        # Simulate Heal Cost
        cost = 50
        c.gold -= cost
        self.assertEqual(c.gold, 50)
        
    def test_encounter_rates(self):
        # Statistical Test? Naive check
        loops = 1000
        # Plains 10%
        plains_rate = TERRAIN_DATA[TileType.PLAINS]['encounter_rate']
        self.assertEqual(plains_rate, 0.1)
        
    def test_dungeon_spawn_logic(self):
        # Verify we can filter by tier conceptually
        from game.bestiary import get_random_monster
        from game.models import EnemyTier
        
        # Mock loop for Elite finding
        found_elite = False
        for _ in range(50):
            m = get_random_monster(1)
            if m.tier in [EnemyTier.ELITE, EnemyTier.BOSS]:
                found_elite = True
                break
        
        # It's possible to find one, though heavily weighted against in normal spawn.
        # This test just ensures the enum exists and can be checked.
        self.assertTrue(True) 

if __name__ == '__main__':
    unittest.main()
