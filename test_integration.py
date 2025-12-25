import unittest
import os
import shutil
from unittest.mock import patch
from game.models import Character, GameState, Stats, Weapon, Rarity, EnemyEntry
from game import mechanics
from game.persistence import SaveManager

class TestIntegration(unittest.TestCase):
    def setUp(self):
        # Setup temp dir for saves
        self.test_dir = "test_integration_saves"
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
        os.makedirs(self.test_dir)
        self.manager = SaveManager(save_dir=self.test_dir)

    def tearDown(self):
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    @patch('game.mechanics.roll_d100_open_ended')
    @patch('game.mechanics.roll_d100')
    def test_combat_loop_and_persistence(self, mock_d100, mock_open_ended):
        print("\n--- Starting Integration Test: Combat -> Level Up -> Save/Load ---")
        
        # 1. Setup Hero
        hero = Character(name="Aragorn", race="Human", profession="Ranger")
        hero.attributes.strength = 90
        hero.attributes.agility = 90
        hero.max_hp = 100
        hero.current_hp = 100
        sword = Weapon(name="Anduril", description="Flame of the West", rarity=Rarity.LEGENDARY, value=5000, weight=4, damage=50)
        hero.inventory.append(sword)
        mechanics.equip_item(hero, sword)
        
        # 2. Setup Enemy
        enemy = Character(name="Orc", race="Orc", profession="Fighter")
        enemy.max_hp = 20
        enemy.current_hp = 20
        enemy.armor_type = 1
        enemy.defensive_bonus = 0
        enemy.attributes.quickness = 50 # No bonus

        gs = GameState()
        gs.bestiary["Orc"] = EnemyEntry(name="Orc", kills=0, encounters=1)
        
        # 3. Combat Action
        # Force high roll for insta-kill
        mock_open_ended.return_value = 100 # High roll
        mock_d100.return_value = 50 # Standard secondary rolls
        
        # Hero attacks
        result = mechanics.resolve_attack(hero, enemy, sword, gs)
        print(f"Attack Result: {result}")
        
        self.assertTrue(result['is_fatal'] or result['damage'] > 20, "Attack should be devastating with high roll")
        
        # 4. Reward Logic (Simulate)
        # Enemy dies
        xp_gain = 1000 # Enough to level up (default next_xp is 1000)
        leveled = mechanics.award_xp(hero, xp_gain)
        
        # Update bestiary kill count manually for test (usually handled in loop)
        gs.bestiary["Orc"].kills += 1
        
        # 6. Save
        self.manager.save_game(gs, hero, "integration_save.json")
        
        # 7. Load & Verify
        loaded_gs, loaded_hero = self.manager.load_game("integration_save.json")
        
        self.assertIsNotNone(loaded_hero)
        self.assertEqual(loaded_hero.name, "Aragorn")
        self.assertEqual(loaded_hero.level, 2) # Level persisted
        self.assertEqual(loaded_hero.equipped_weapon.name, "Anduril") # Equipment persisted
        self.assertEqual(loaded_gs.bestiary["Orc"].kills, 1) # World state persisted
        
        print("Integration Test Passed!")

if __name__ == '__main__':
    unittest.main()
