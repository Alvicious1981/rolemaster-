import unittest
from unittest.mock import MagicMock, patch
from game.narrator import Narrator, GameLoop
from game.models import GameState, Character, EnemyTier, Weapon, Rarity

class TestRiskReward(unittest.TestCase):
    def setUp(self):
        self.game = GameLoop()
        # Mock Player
        self.game.player.gold = 100
        self.game.player.current_hp = 100
        self.game.player.max_hp = 100
        self.game.player.equipped_weapon = Weapon("Sword", "", Rarity.COMMON, 10, 1, 10)
        
        # Mock Enemy
        self.game.current_enemy = Character(name="Goblin", race="Goblin", profession="Warrior")
        self.game.current_enemy.tier = EnemyTier.WEAK
        self.game.current_enemy.level = 1
        self.game.current_enemy.current_hp = 20

    @patch('random.random')
    def test_flee_success(self, mock_random):
        # Force success (< 0.60)
        mock_random.return_value = 0.1
        
        initial_gold = self.game.player.gold
        output = self.game.process_turn("flee")
        
        # Check Gold Loss
        expected_gold = int(initial_gold * 0.90)
        self.assertEqual(self.game.player.gold, expected_gold)
        # Check Enemy Removed
        self.assertIsNone(self.game.current_enemy)
        self.assertIn("fled", output["text"])

    @patch('game.mechanics.resolve_attack')
    @patch('random.random')
    def test_flee_fail(self, mock_random, mock_resolve):
        # Force fail (> 0.60)
        mock_random.return_value = 0.9
        
        # Mock Damage
        mock_resolve.return_value = {
            "roll_raw": 50, "net_roll": 100, "damage": 10, 
            "critical_severity": None, "formatted_crit": "", 
            "is_fatal": False, "flavor": "hit"
        }
        
        initial_hp = self.game.player.current_hp
        output = self.game.process_turn("flee")
        
        # Check Damage Taken (Enemy attacks)
        self.assertEqual(self.game.player.current_hp, initial_hp - 10)
        # Enemy still there
        self.assertIsNotNone(self.game.current_enemy)
        self.assertIn("failed to escape", output["text"])

if __name__ == '__main__':
    unittest.main()
