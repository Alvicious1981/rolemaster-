import unittest
from game.models import GameState, Character, Stats, Quest
from game.quests import QuestManager
from game.spells import ICE_LAW, PROTECTION, Spell
from game.effects import StatusEffect

class TestExpansion(unittest.TestCase):
    def setUp(self):
        self.gamestate = GameState()
        self.player = Character(name="Hero", race="Human", profession="Mage", attributes=Stats(), level=5)
        
    def test_quest_generation(self):
        q = QuestManager.generate_random_quest(player_level=1)
        self.assertIn("Hunt:", q.title)
        self.assertTrue(q.target_count >= 3)
        self.assertFalse(q.is_completed)
        print(f"Generated Quest: {q.title}")

    def test_quest_update(self):
        q = Quest(title="Kill Goblins", description="...", target_enemy="Goblin", target_count=2, current_count=0)
        self.gamestate.quest_log.append(q)
        
        # Kill 1
        msgs = QuestManager.check_kill(self.gamestate, "Goblin Scout") # Should match "Goblin"
        self.assertEqual(q.current_count, 1)
        self.assertEqual(len(msgs), 0)
        
        # Kill 2
        msgs = QuestManager.check_kill(self.gamestate, "Goblin Warrior")
        self.assertEqual(q.current_count, 2)
        self.assertTrue(q.is_completed)
        self.assertTrue(len(msgs) > 0)
        print(f"Quest Notification: {msgs[0]}")

    def test_ice_spells(self):
        spell = ICE_LAW.get_spell(2) # Numbness
        self.assertEqual(spell.name, "Numbness")
        self.assertIsInstance(spell.effects[0], StatusEffect)
        self.assertEqual(spell.effects[0].status_name, "Slowed")

    def test_protection_spells(self):
        spell = PROTECTION.get_spell(3) # Shield
        self.assertEqual(spell.name, "Shield")
        self.assertEqual(spell.effects[0].magnitude, 25)

if __name__ == '__main__':
    unittest.main()
