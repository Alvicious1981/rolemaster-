from typing import List, Optional, Tuple, Dict, Any
import random
from game.models import Quest, GameState, Character, Rarity
from game.loot import generate_loot

class QuestManager:
    """Manages quest generation and updates."""
    
    MONSTERS_BY_LEVEL = {
        1: ["Goblin", "Giant Rat"],
        2: ["Orc", "Wolf"],
        3: ["Orc Warrior", "Dire Wolf"],
        4: ["Troll", "Cultist"],
        5: ["Ogre", "Dark Priest"],
        10: ["Dragon"]
    }

    @staticmethod
    def generate_random_quest(player_level: int) -> Quest:
        """Creates a hunting quest appropriate for the player level."""
        # Determine target
        lvl_key = max(k for k in QuestManager.MONSTERS_BY_LEVEL.keys() if k <= player_level)
        possible_targets = QuestManager.MONSTERS_BY_LEVEL.get(lvl_key, ["Goblin"])
        target = random.choice(possible_targets)
        
        count = random.randint(3, 5)
        
        # Create Quest
        q = Quest(
            title=f"Hunt: {target}",
            description=f"The local guild requires you to eliminate {count} {target}s threatening the area.",
            target_enemy=target, # Assuming target_enemy maps to target_name in the new dataclass structure
            target_count=count,
            reward_gold=count * 10,
            reward_xp=count * 50,
            reward_faction=None, # Defaulting to None as per the example
            current_count=0,
        )
        return q

    @staticmethod
    def check_kill(gamestate: GameState, enemy_name: str) -> List[str]:
        """
        Updates quests based on an enemy kill.
        Returns a list of notification strings for completed quests.
        """
        notifications = []
        
        for quest in gamestate.quest_log:
            if not quest.is_completed and quest.target_enemy:
                # Basic string matching; could be more robust
                if quest.target_enemy in enemy_name:
                    quest.current_count += 1
                    
                    # Check completion
                    if quest.current_count >= quest.target_count:
                        quest.is_completed = True
                        notifications.append(f"🏆 Quest Complete: {quest.title}!")
                        # Note: XP/Gold application happens separately or we can return a reward dict
        
        return notifications
