import unittest
from game.mechanics import generate_attributes, apply_race_bonuses, RACES_DATA
from game.models import Character
from game.spells import ALL_SPELL_LISTS

class TestContentExpansion(unittest.TestCase):
    def test_race_bonuses(self):
        # Create Orc
        char = Character(name="OrcTest", race="Orc", profession="Fighter")
        char.attributes = generate_attributes()
        base_str = char.attributes.strength
        base_con = char.attributes.constitution
        
        apply_race_bonuses(char)
        
        print(f"Orc Str: {base_str} -> {char.attributes.strength}")
        print(f"Orc Con: {base_con} -> {char.attributes.constitution}")
        
        # Orc should have +10 Str, +5 Con
        self.assertEqual(char.attributes.strength, min(100, base_str + 10))
        self.assertEqual(char.attributes.constitution, min(100, base_con + 5))

    def test_new_spells(self):
        # Check Lightning Law
        self.assertIn("Lightning Law", ALL_SPELL_LISTS)
        ll = ALL_SPELL_LISTS["Lightning Law"]
        self.assertIsNotNone(ll.get_spell(1))
        self.assertEqual(ll.get_spell(1).name, "Shock")
        
        # Check Greater Heal
        sm = ALL_SPELL_LISTS["Spirit Mastery"]
        self.assertTrue(any(s.name == "Greater Healing" for s in sm.spells.values()))

if __name__ == '__main__':
    unittest.main()
