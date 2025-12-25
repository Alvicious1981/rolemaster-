import unittest
from game.loot import generate_gold_drop
from game.mechanics import resolve_attack
from game.models import Character, Weapon, Armor, GameState, Rarity, Item

class TestPolishSprint(unittest.TestCase):
    def test_gold_economy(self):
        """Verify gold generation is within range."""
        for level in [1, 5, 10]:
            gold = generate_gold_drop(level)
            expected_base = level * 10
            # Range is base -5 to +10, max(1, ...)
            self.assertGreaterEqual(gold, 1)
            # Rough bounds check
            self.assertGreaterEqual(gold, expected_base - 5)
            self.assertLessEqual(gold, expected_base + 10)
            
    def test_visual_feedback(self):
        """Verify resolve_attack returns flavor types."""
        player = Character(name="Attacker", race="Human", profession="Fighter")
        target = Character(name="Defender", race="Orc", profession="Fighter")
        # Ensure target has armor for 'wobble' possibility
        target.equipped_armor = Armor(name="Plate", description="", rarity=Rarity.COMMON, value=1, weight=1, armor_type=20, defensive_bonus=50)
        # Make sure weapon has name for skill lookup
        player.equipped_weapon = Weapon(name="Longsword", description="Debug", rarity=Rarity.COMMON, value=0, weight=1, damage=10)
        target.equipped_weapon = Weapon(name="Sword", description="", rarity=Rarity.COMMON, value=1, weight=1, damage=1) # Parrying weapon
        
        gs = GameState()
        
        # Test generic result structure
        result = resolve_attack(player, target, player.equipped_weapon, gs)
        self.assertIn('flavor', result)
        valid_flavors = ["hit", "miss", "dodge", "parry", "wobble", "Critical", "Normal"] # Accepted flavors
        self.assertIn(result['flavor'], valid_flavors)

if __name__ == '__main__':
    unittest.main()
