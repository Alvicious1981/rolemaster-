import unittest
from unittest.mock import MagicMock, patch
from game.narrator import ImageGeneratorService, Narrator, GameLoop

class TestNarratorSystem(unittest.TestCase):
    
    def test_image_quota(self):
        service = ImageGeneratorService()
        service.MAX_DAILY_IMAGES = 2
        
        # 1. Success
        img1 = service.generate_image("A cool dragon", "dragon1")
        self.assertIsNotNone(img1)
        
        # 2. Success
        img2 = service.generate_image("A cool dungeon", "dungeon1")
        self.assertIsNotNone(img2)
        
        # 3. Fail (Quota)
        img3 = service.generate_image("A cool sword", "sword1")
        self.assertIsNone(img3)
        
        # 4. Success (Cache Hit despite quota)
        img4 = service.generate_image("A cool dragon", "dragon1")
        self.assertIsNotNone(img4)
        self.assertEqual(img4, img1)

    @patch('game.narrator.genai')
    def test_narrator_init(self, mock_genai):
        with patch.dict('os.environ', {'GOOGLE_API_KEY': 'fake_key'}):
            n = Narrator()
            self.assertIsNotNone(n.model)
            mock_genai.configure.assert_called()

    def test_game_loop_flow(self):
        loop = GameLoop()
        # Mock narrator to avoid API need
        loop.narrator.narrate_generic = MagicMock(return_value="You see a dark cave.")
        loop.narrator.narrate_combat = MagicMock(return_value="You hit the goblin!")
        
        # Test Generic
        res = loop.process_turn("Look around")
        self.assertIn("dark cave", res['text'])
        
        # Test Attack (spawns enemy)
        res2 = loop.process_turn("Attack")
        self.assertIn("Goblin steps out", res2['text'])
        self.assertIn("You hit the goblin", res2['text'])
        
        # Test Trigger Heuristic (Manual injection needed? logic checks text)
        loop.narrator.narrate_generic = MagicMock(return_value="You arrived at the Citadel of Light.")
        
        res3 = loop.process_turn("Go to citadel")
        # Check if image service was called?
        # Since logic isn't mocked deeply, we check output structure. Output image should be valid or try to be.
        # Img service is real object, so it should generate.
        self.assertIsNotNone(res3['image'])

if __name__ == '__main__':
    unittest.main()
