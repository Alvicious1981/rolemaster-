import unittest
from game.models import Character, Stats, EnemyTier, Rarity, Weapon, Armor
from game.bestiary import get_random_monster, scale_enemy, GOBLIN_WARRIOR, MONSTER_TEMPLATES
from game.loot import generate_loot

class TestProcedural(unittest.TestCase):
    def test_enemy_scaling(self):
        # 1. Test Tier Multipliers
        base_hp = GOBLIN_WARRIOR.max_hp
        
        weak_gobbo = scale_enemy(GOBLIN_WARRIOR, 1, EnemyTier.WEAK)
        self.assertTrue(weak_gobbo.max_hp < base_hp, "Weak should have less HP")
        self.assertIn("Weak", weak_gobbo.name)

        boss_gobbo = scale_enemy(GOBLIN_WARRIOR, 1, EnemyTier.BOSS)
        self.assertTrue(boss_gobbo.max_hp > base_hp * 4, "Boss should have massive HP")
        self.assertIn("Boss", boss_gobbo.name)
        
    def test_enemy_spawning(self):
        # Generate 50 enemies and check tier distribution roughly
        tiers = {t:0 for t in EnemyTier}
        for _ in range(50):
            m = get_random_monster(5)
            tiers[m.tier] += 1
            self.assertEqual(m.level, 5, "Monster level should match player level")
        
        print(f"Tier Distribution (n=50): {tiers}")
        self.assertTrue(tiers[EnemyTier.WEAK] + tiers[EnemyTier.MEDIUM] > 0)
        
    def test_loot_scaling(self):
        # Generate high level loot
        for _ in range(100):
            drops = generate_loot(10)
            if drops:
                item = drops[0]
                if isinstance(item, Weapon):
                    # Check scaling
                    if item.rarity == Rarity.LEGENDARY:
                         self.assertTrue(item.damage > 20, "Legendary weapon should be strong")
                         print(f"Legendary Found: {item.name} ({item.damage} DMG)")

if __name__ == '__main__':
    unittest.main()
