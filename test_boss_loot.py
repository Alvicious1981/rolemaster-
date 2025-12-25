import unittest
from game.loot import BOSS_LOOT_TABLE, generate_boss_loot
from game.models import Rarity, Item

class TestBossLoot(unittest.TestCase):
    def test_table_integrity(self):
        """Check all 5 bosses have items."""
        targets = [
            "Crimson Weaver", "Corpse Amalgam", "Void Sentinel", 
            "Rotting Colossus", "Whispering Shade"
        ]
        for t in targets:
            self.assertIn(t, BOSS_LOOT_TABLE)
            item = BOSS_LOOT_TABLE[t]
            self.assertEqual(item.rarity, Rarity.LEGENDARY)
            
    def test_generation_logic(self):
        """Check generation strips 'Boss ' prefix and returns correct item."""
        # Test Direct
        drops = generate_boss_loot("Crimson Weaver")
        self.assertEqual(len(drops), 1)
        self.assertEqual(drops[0].name, "Fang of the Weaver")
        
        # Test with Prefix (as seen in game logic)
        drops_p = generate_boss_loot("Boss Crimson Weaver")
        self.assertEqual(len(drops_p), 1)
        self.assertEqual(drops_p[0].name, "Fang of the Weaver")
        
        # Test Invalid
        drops_i = generate_boss_loot("Goblin")
        self.assertEqual(len(drops_i), 0)

if __name__ == '__main__':
    unittest.main()
