import unittest
from game.bestiary import get_random_monster
from game.loot import generate_loot
from game.models import Rarity

class TestEncounters(unittest.TestCase):
    def test_spawn_scaling(self):
        # Level 1 spawn
        m1 = get_random_monster(1)
        self.assertIsNotNone(m1)
        self.assertIn(m1.name, ["Goblin Warrior", "Dire Wolf"])
        
        # Level 3 spawn
        m3 = get_random_monster(3)
        self.assertIn(m3.name, ["Orc Berserker", "Dark Cultist"])
        
    def test_loot_generation(self):
        # Generate loot many times to catch items
        found_item = False
        found_rare = False
        
        for _ in range(100):
            drops = generate_loot(level=5)
            if drops:
                found_item = True
                item = drops[0]
                if item.rarity in [Rarity.UNCOMMON, Rarity.RARE]:
                    found_rare = True
        
        self.assertTrue(found_item, "Should drop something eventually")
        self.assertTrue(found_rare, "Should drop something better than common eventually at lvl 5")

if __name__ == "__main__":
    unittest.main()
