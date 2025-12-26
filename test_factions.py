import unittest
from game.models import Character
from game.mechanics import modify_reputation

class TestFactions(unittest.TestCase):
    def test_reputation_gain(self):
        char = Character(name="Hero", race="Human", profession="Fighter")
        
        # Initial
        self.assertEqual(char.factions["Kingdom"], 0)
        
        # Gain
        msg = modify_reputation(char, "Kingdom", 10)
        print(msg)
        self.assertEqual(char.factions["Kingdom"], 10)
        
        # Max limit
        modify_reputation(char, "Kingdom", 150)
        self.assertEqual(char.factions["Kingdom"], 100) # Capped at 100
        
        # Negative
        modify_reputation(char, "Kingdom", -200)
        self.assertEqual(char.factions["Kingdom"], -100) # Capped at -100

if __name__ == '__main__':
    unittest.main()
