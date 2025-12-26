import unittest
from game.models import Character, Weapon, GameState, Rarity
from game.mechanics import resolve_attack
from game.narrator import Narrator

class TestNarrativeCombat(unittest.TestCase):
    def test_narrative_flow(self):
        # Setup
        p = Character("Hero", "Human", "Fighter")
        p.equipped_weapon = Weapon("Epic Sword", "Desc", Rarity.EPIC, 100, 10, 20)
        p.defensive_bonus = 0 # Initialize for test
        e = Character("Goblin", "Orc", "Fighter")
        e.current_hp = 50
        e.defensive_bonus = 0 # Initialize for test
        gs = GameState()
        
        # Test Resolve
        result = resolve_attack(p, e, p.equipped_weapon, gs)
        
        # Check Event
        self.assertIn("event", result)
        event = result["event"]
        print(f"Event Captured: {event.summary()}")
        self.assertEqual(event.attacker_name, "Hero")
        
        # Test Narrator
        n = Narrator()
        text = n.narrate_combat(p, e, result)
        print(f"Narrative Output: {text}")
        
        self.assertIn("Goblin", text) # Target usually mentioned
        self.assertIn("**(", text) # Check for damage highlight

if __name__ == '__main__':
    unittest.main()
