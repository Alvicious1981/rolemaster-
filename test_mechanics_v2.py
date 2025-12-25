import unittest
from game.models import Character, GameState, Stats, Weapon, Rarity
from game import mechanics
from game import spells

class TestMechanicsV2(unittest.TestCase):
    
    def test_level_up(self):
        p = Character(name="TestHero", race="Human", profession="Mage")
        p.current_xp = 900
        p.next_level_xp = 1000
        p.development_points = 0
        
        # Award 50 (Total 950) -> No Level Up
        leveled = mechanics.award_xp(p, 50)
        self.assertFalse(leveled)
        self.assertEqual(p.current_xp, 950)
        
        # Award 100 (Total 1050) -> Level Up!
        leveled = mechanics.award_xp(p, 100)
        self.assertTrue(leveled)
        self.assertEqual(p.level, 2)
        self.assertEqual(p.development_points, 10)
        self.assertEqual(p.next_level_xp, 1500) # 1000 * 1.5

    def test_spend_dp(self):
        p = Character(name="TestHero", race="Human", profession="Mage")
        p.development_points = 10
        p.attributes.strength = 50
        
        # Spend on Stat
        msg = mechanics.spend_dp(p, 'stat', 'strength')
        self.assertIn("Increased strength", msg)
        self.assertTrue(p.attributes.strength > 50)
        self.assertEqual(p.development_points, 9)
        
        # Spend on Skill
        msg = mechanics.spend_dp(p, 'skill', 'Fireball')
        self.assertIn("Increased Fireball ranks", msg)
        self.assertEqual(p.skills['Fireball'].ranks, 1)
        self.assertEqual(p.development_points, 8)

    from unittest.mock import patch

    @patch('game.mechanics.roll_d100_open_ended')
    def test_magic_casting(self, mock_roll):
        mock_roll.return_value = 50 # Safe roll
        
        caster = Character(name="Merlin", race="Human", profession="Mage")
        caster.attributes.intelligence = 90
        caster.max_pp = 10
        caster.current_pp = 10
        
        # Cast Fire Bolt I (Lvl 3, Cost 3)
        res = mechanics.cast_spell(caster, None, "Fire Law", 3)
        self.assertTrue(res['success'], f"Failed: {res.get('message')}")
        self.assertEqual(caster.current_pp, 7) # 10 - 3
        self.assertIn("Fire Bolt I", res['message'])
        
        # Cast too expensive
        res_fail = mechanics.cast_spell(caster, None, "Fire Law", 10) # Cost 10
        self.assertFalse(res_fail['success']) # 7 < 10

    def test_turn_maintenance(self):
        gs = GameState()
        p = Character(name="Bleeder", race="Human", profession="Fighter")
        p.current_hp = 20
        p.status_effects.append("Bleeding 5/round")
        p.status_effects.append("Stunned 2 rounds")
        
        msgs = mechanics.process_end_of_turn(gs, p)
        
        # Check Bleed
        self.assertEqual(p.current_hp, 15)
        self.assertIn("You bleed for 5 damage.", msgs)
        self.assertIn("Bleeding 5/round", p.status_effects)
        
        # Check Stun Decrement
        self.assertIn("You are stunned!", msgs)
        self.assertIn("Stunned 1 rounds", p.status_effects)
        
        # Turn 2
        msgs2 = mechanics.process_end_of_turn(gs, p)
        self.assertEqual(p.current_hp, 10)
        # Stun should expire
        self.assertIn("You recover from stun.", msgs2)
        # Verify Stunned is gone (or not in list)
        has_stun = any("Stunned" in s for s in p.status_effects)
        self.assertFalse(has_stun)

    def test_equip(self):
        p = Character(name="Knight", race="Human", profession="Fighter")
        sword = Weapon(name="Excalibur", description="Holy Sword", rarity=Rarity.LEGENDARY, value=1000, weight=5, damage=50)
        p.inventory.append(sword)
        
        msg = mechanics.equip_item(p, sword)
        self.assertIn("Equipped weapon", msg)
        self.assertEqual(p.equipped_weapon.name, "Excalibur")
        self.assertNotIn(sword, p.inventory)
        
        # Swap
        club = Weapon(name="Club", description="Wooden Club", rarity=Rarity.COMMON, value=5, weight=3, damage=5)
        p.inventory.append(club)
        mechanics.equip_item(p, club)
        self.assertEqual(p.equipped_weapon.name, "Club")
        self.assertIn(sword, p.inventory) # Excalibur returned to bag

if __name__ == '__main__':
    unittest.main()
