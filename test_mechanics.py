import unittest
from unittest.mock import patch
from game.mechanics import roll_d100_open_ended, resolve_attack, generate_attributes, advance_time
from game.models import Character, Weapon, Stats, GameState, WeatherState

class TestMechanics(unittest.TestCase):

    @patch('random.randint')
    def test_open_ended_high(self, mock_randint):
        # Sequence: 98 (High OE), 50 (End) -> 148
        mock_randint.side_effect = [98, 50]
        result = roll_d100_open_ended()
        self.assertEqual(result, 148)
        
    @patch('random.randint')
    def test_open_ended_low(self, mock_randint):
        # Sequence: 03 (Low OE), 50 (High OE check? No, normal subtraction) -> 3 - 50 = -47
        # Logic: 01-05 -> roll again subtract.
        mock_randint.side_effect = [3, 50]
        result = roll_d100_open_ended()
        self.assertEqual(result, -47)

    @patch('random.randint')
    def test_open_ended_low_exploded(self, mock_randint):
        # Sequence: 03 (Low), 98 (High OE on sub roll), 50 (End) 
        # Formula: 3 - (98 + 50) = 3 - 148 = -145
        mock_randint.side_effect = [3, 98, 50]
        result = roll_d100_open_ended()
        self.assertEqual(result, -145)

    def test_resolve_attack(self):
        attacker = Character(name="Attacker", race="Human", profession="Fighter")
        attacker.attributes.strength = 80
        # No skill set, defaults
        
        defender = Character(name="Defender", race="Human", profession="Fighter")
        defender.armor_type = 1 # Skin
        defender.defensive_bonus = 0
        defender.attributes.quickness = 50 
        
        weapon = Weapon(name="Fist", description="", rarity="Common", value=0, weight=0, damage=5)
        
        ks = GameState()
        
        # Test a standard hit
        # We need to mock the roll inside resolve_attack or rely on averages? 
        # Easier to mock just the roll_d100_open_ended function if we want determinism.
        with patch('game.mechanics.roll_d100_open_ended', return_value=80):
            # OB = 40 (Fist default skill) + 80 (Str) = 120
            # Net = 80 + 120 = 200.
            # AT 1 lookup: 200 - 3 = 197.
            # 197 >= 180 -> 'E'.
            
            result = resolve_attack(attacker, defender, weapon, ks)
            self.assertTrue(result['damage'] > 0)
            self.assertEqual(result['crit_severity'], 'E')
            print(f"\nAttack Result: {result}")

    def test_time_advance(self):
        gs = GameState()
        advance_time(gs, 25)
        self.assertEqual(gs.world_time_days, 1)
        self.assertEqual(gs.world_time_hours, 1)

if __name__ == '__main__':
    unittest.main()
