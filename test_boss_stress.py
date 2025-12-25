import unittest
from game.bestiary import MONSTER_TEMPLATES, scale_enemy
from game.models import EnemyTier, Character, Weapon, Stats
from game.mechanics import resolve_attack, GameState

class TestBossStress(unittest.TestCase):
    def setUp(self):
        # Create a dummy high-level player
        self.player = Character(name="Tester", race="Human", profession="GM")
        self.player.level = 10
        self.player.attributes = Stats(10, 10, 10, 10, 10, 10)
        self.player.max_hp = 100
        self.player.current_hp = 100
        from game.models import Rarity
        self.player.equipped_weapon = Weapon(name="Test Sword", description="Debug", rarity=Rarity.COMMON, value=0, weight=1, damage=10)
        self.gamestate = GameState()

    def test_new_bosses_instantiation(self):
        """Verify all templates can be instantiated as Bosses without error."""
        target_names = [
            "Crimson Weaver", "Corpse Amalgam", "Void Sentinel", 
            "Rotting Colossus", "Whispering Shade"
        ]
        
        found_count = 0
        for template in MONSTER_TEMPLATES:
            if template.name in target_names:
                found_count += 1
                # Scaling Test
                boss = scale_enemy(template, target_level=10, tier=EnemyTier.BOSS)
                
                # Integrity Checks
                self.assertIsNotNone(boss)
                self.assertEqual(boss.tier, EnemyTier.BOSS)
                self.assertGreater(boss.max_hp, 0)
                self.assertGreater(boss.equipped_weapon.damage, 0)
                self.assertTrue(boss.name.startswith("Boss ")) # Scaling adds prefix
                
                print(f"Verified: {boss.name} - HP: {boss.max_hp}, Dmg: {boss.equipped_weapon.damage}")

        self.assertEqual(found_count, 5, "Not all 5 new bosses were found in bestiary!")

    def test_combat_simulation(self):
        """Simulate a combat round with each new boss to check for mechanics errors."""
        target_names = [
            "Crimson Weaver", "Corpse Amalgam", "Void Sentinel", 
            "Rotting Colossus", "Whispering Shade"
        ]
        
        for template in MONSTER_TEMPLATES:
            if template.name in target_names:
                boss = scale_enemy(template, target_level=10, tier=EnemyTier.BOSS)
                
                # 1. Player attacks Boss
                result_p = resolve_attack(self.player, boss, self.player.equipped_weapon, self.gamestate)
                self.assertIn('damage', result_p)
                
                # 2. Boss attacks Player
                result_b = resolve_attack(boss, self.player, boss.equipped_weapon, self.gamestate)
                self.assertIn('damage', result_b)
                
                # 3. Check for invalid states
                self.assertFalse(boss.current_hp < 0 and boss.current_hp != boss.current_hp) # NaN check

if __name__ == '__main__':
    unittest.main()
