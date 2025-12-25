import unittest
from game.models import Character, Stats
from game.mechanics import cast_spell
from game.spells import ALL_SPELL_LISTS

class TestMagicSystem(unittest.TestCase):
    def setUp(self):
        self.stats = Stats(100, 100, 100, 100, 100, 100, 100, 100, 100, 100)
        self.caster = Character(name="Merlin", race="Human", profession="Mage", attributes=self.stats)
        self.caster.max_pp = 100
        self.caster.current_pp = 100
        self.caster.level = 5
        self.caster.attributes.intelligence = 90 # High int

        self.target = Character(name="Orc", race="Human", profession="Fighter", attributes=self.stats)
        self.target.max_hp = 100
        self.target.current_hp = 100

    def test_damage_spell(self):
        # Fire Bolt I (L3) - 1d10+5
        initial_hp = self.target.current_hp
        result = cast_spell(self.caster, self.target, "Fire Law", 3)
        self.assertTrue(result["success"])
        self.assertLess(self.target.current_hp, initial_hp)
        print(f"Fire Bolt Result: {result['message']}")

    def test_heal_spell(self):
        # Minor Healing (L2 Spirit Mastery) - 1d10
        self.target.current_hp = 50
        result = cast_spell(self.caster, self.target, "Spirit Mastery", 2)
        self.assertTrue(result["success"])
        self.assertGreater(self.target.current_hp, 50)
        print(f"Heal Result: {result['message']}")

    def test_status_spell(self):
        # Sleep V (L1 Spirit Mastery) - Sleep
        result = cast_spell(self.caster, self.target, "Spirit Mastery", 1)
        self.assertTrue(result["success"])
        found_sleep = any("Sleep" in s for s in self.target.status_effects)
        self.assertTrue(found_sleep)
        print(f"Sleep Result: {result['message']}")

    def test_not_enough_pp(self):
        self.caster.current_pp = 0
        result = cast_spell(self.caster, self.target, "Fire Law", 1)
        self.assertFalse(result["success"])
        self.assertEqual(result["message"], "Not enough Power Points.")

if __name__ == '__main__':
    unittest.main()
