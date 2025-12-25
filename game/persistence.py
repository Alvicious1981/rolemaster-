import json
import os
from typing import Tuple, Dict, Any, Optional
from game.models import Character, GameState

class SaveManager:
    def __init__(self, save_dir: str = "saves"):
        self.save_dir = save_dir
        if not os.path.exists(self.save_dir):
            os.makedirs(self.save_dir)

    def save_game(self, gamestate: GameState, player: Character, filename: str = "savegame.json"):
        """Serializes current state to JSON."""
        data = {
            "gamestate": gamestate.to_dict(),
            "player": player.to_dict()
        }
        
        filepath = os.path.join(self.save_dir, filename)
        try:
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=4)
            print(f"Game saved successfully to {filepath}")
        except Exception as e:
            print(f"Error saving game: {e}")

    def load_game(self, filename: str = "savegame.json") -> Tuple[Optional[GameState], Optional[Character]]:
        """Loads and reconstructs state from JSON."""
        filepath = os.path.join(self.save_dir, filename)
        
        if not os.path.exists(filepath):
            print("Save file not found.")
            return None, None
            
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            
            gs = GameState.from_dict(data['gamestate'])
            player = Character.from_dict(data['player'])
            
            print(f"Game loaded successfully from {filepath}")
            return gs, player
            
        except Exception as e:
            print(f"Error loading game: {e}")
            return None, None

    def save_cache(self, cache: Dict[str, str], filename: str = "cache.json"):
        filepath = os.path.join(self.save_dir, filename)
        with open(filepath, 'w') as f:
            json.dump(cache, f)

    def load_cache(self, filename: str = "cache.json") -> Dict[str, str]:
        filepath = os.path.join(self.save_dir, filename)
        if not os.path.exists(filepath):
            return {}
        try:
            with open(filepath, 'r') as f:
                return json.load(f)
        except Exception:
            return {}
