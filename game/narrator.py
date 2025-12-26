import os
import logging
from typing import Dict, Any, Optional
import google.generativeai as genai
from game.models import GameState, Character, WeatherState, Weapon, EnemyTier, Rarity
from game.map_system import WorldMap, TERRAIN_DATA
from game import mechanics
from game.bestiary import get_random_monster
from game.loot import generate_loot
from game.quests import QuestManager


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from game.config import MAX_DAILY_IMAGES

class ImageGeneratorService:
    def __init__(self):
        self.daily_images_generated = 0
        self.MAX_DAILY_IMAGES = MAX_DAILY_IMAGES
        self.image_cache: Dict[str, str] = {} # Key -> Image Data/URL
        
        # Initialize Image Model (Assuming same library or specific endpoint)
        # For this prototype, we'll assume genai has an image capability or we mock it
        self.model = None 

    def generate_image(self, prompt: str, context_key: str) -> Optional[str]:
        """
        Generates an image if quota allows and not cached.
        Returns the image (or path/url) or None.
        """
        # 1. Check Cache
        if context_key in self.image_cache:
            logger.info(f"Image cache hit for: {context_key}")
            return self.image_cache[context_key]
        
        # 2. Check Quota
        if self.daily_images_generated >= self.MAX_DAILY_IMAGES:
            logger.warning("Daily image quota reached. Skipping generation.")
            return None
            
        # 3. Generate (Circuit Breaker)
        try:
            # Placeholder for actual API call
            # response = self.model.generate_content(prompt) # Hypothetical
            logger.info(f"Generating image for: {prompt}")
            
            # Simulate success
            fake_image_result = f"[Generated Image: {context_key}]"
            
            self.daily_images_generated += 1
            self.image_cache[context_key] = fake_image_result
            return fake_image_result
            
        except Exception as e:
            logger.error(f"Image generation failed: {e}")
            return None

class Narrator:
    def __init__(self):
        self.api_key = os.environ.get("GOOGLE_API_KEY")
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            logger.warning("No GOOGLE_API_KEY found. Narrator will be disabled/mocked.")
            self.model = None

    def construct_system_prompt(self, gamestate: GameState) -> str:
        """Builds context string from game state."""
        # Summarize active quests
        quests_summary = ", ".join([q.title for q in gamestate.quest_log if not q.is_completed]) or "None"
        
        prompt = (
            f"Current World Time: Day {gamestate.world_time_days}, Hour {gamestate.world_time_hours}.\n"
            f"Weather: {gamestate.weather.value}.\n"
            f"Active Quests: {quests_summary}.\n"
            "You are the Game Master (GM) for a visceral, gritty RPG. "
            "Describe the scene and action based on the player's input and mechanical results. "
            "Be brief but evocative."
        )
        return prompt

    def narrate_combat(self, attacker: Character, defender: Character, result: Dict[str, Any]) -> str:
        event = result.get("event")
        if not event:
            return f"Mechanics: {result['damage']} damage. {result['critical_text']}"
            
        # 1. Template Engine (Fallback or Preferred if no LLM)
        # We can make this rich!
        import random
        
        # KEY: We construct the narrative based on tags
        templates = []
        
        if event.is_crit:
            if "slash" in event.flavor_tags:
                templates.append(f"{event.attacker_name}'s {event.weapon_name} flashes, carving a deep wound into {event.target_name}!")
                templates.append(f"A brutal slash from {event.attacker_name} catches {event.target_name} off guard!")
            elif "crush" in event.flavor_tags:
                templates.append(f"{event.attacker_name} brings the {event.weapon_name} down on {event.target_name} with bone-shattering force!")
            else:
                templates.append(f"CRITICAL HIT! {event.attacker_name} strikes {event.target_name} in a vital point!")
        elif event.damage > 0:
            templates.append(f"{event.attacker_name} strikes {event.target_name} with {event.weapon_name}.")
            templates.append(f"The {event.weapon_name} connects, wounding {event.target_name}.")
            if "fire" in event.flavor_tags:
                templates.append(f"Flames singe {event.target_name} as the attack lands.")
        else: # Miss/Dodge
            if "dodge" in event.flavor_tags:
                templates.append(f"{event.target_name} dances away from the attack.")
            elif "parry" in event.flavor_tags:
                templates.append(f"{event.target_name} parries the blow decisively.")
            else:
                templates.append(f"{event.attacker_name} swings wild, missing {event.target_name}.")
                
        text = random.choice(templates)
        
        # Add fatal modifier
        if event.is_fatal:
            text += f" {event.target_name} collapses, lifeless."
            
        # Add mechanical clarity
        text += f" **({event.damage} DMG)**"
        
        # If LLM is available, we COULD send this text to be 'enhanced', but unnecessary API cost?
        # Let's trust our templates for speed and cost.
        return text

    def narrate_generic(self, user_input: str, gamestate: GameState) -> str:
        if not self.model:
            return "Narrator unavailable. Action processed."
            
        sys_prompt = self.construct_system_prompt(gamestate)
        try:
            chat = self.model.start_chat()
            response = chat.send_message(f"System Context: {sys_prompt}\nPlayer Input: {user_input}")
            return response.text
        except Exception as e:
            logger.error(f"Narrative generation failed: {e}")
            return "The world is silent."

    def narrate_boss_intro(self, enemy: Character) -> str:
        # 1. Check for Static Narrative (from Designer)
        if hasattr(enemy, 'narrative_intro') and enemy.narrative_intro:
             return enemy.narrative_intro
             
        # 2. Fallback to LLM
        if not self.model: return ""
        prompt = f"A powerful enemy appears: {enemy.name} (Tier: {enemy.tier.value}). Describe its menacing entrance and appearance in 2 sentences."
        try:
            return self.model.generate_content(prompt).text
        except: return ""

    def narrate_legendary_find(self, item: Any) -> str:
        # 1. Check for Static Lore
        if hasattr(item, 'lore') and item.lore:
            return item.lore

        # 2. Fallback to LLM
        if not self.model: return ""
        prompt = f"The player found a Legendary item: {item.name}. Describe its aura and history in 2 sentences."
        try:
            return self.model.generate_content(prompt).text
        except: return ""

class GameLoop:
    def __init__(self):
        self.gamestate = GameState()
        self.gamestate.world_map = WorldMap(25, 25) # Expanded World (25x25)
        self.player = Character(name="Hero", race="Human", profession="Mercenary") 
        # Initialize default items
        self.player.equipped_weapon = Weapon(name="Iron Sword", description="", rarity=mechanics.Rarity.COMMON, value=10, weight=5, damage=10)
        
        self.narrator = Narrator()
        self.image_service = ImageGeneratorService()
        
        # Temp opponent
        self.current_enemy: Optional[Character] = None

    def try_move(self, dx: int, dy: int) -> Dict[str, Any]:
        """Attempts to move the player and returns output dict."""
        output = {
            "text": "",
            "notifications": []
        }
        
        if not self.gamestate.world_map: 
            output["text"] = "No Map Loaded!"
            return output
        
        nx = self.gamestate.player_x + dx
        ny = self.gamestate.player_y + dy
        
        # Check Bounds
        if self.gamestate.world_map.get_tile(nx, ny):
            self.gamestate.player_x = nx
            self.gamestate.player_y = ny
            self.gamestate.world_map.reveal_radius(nx, ny, 1)
            
            tile = self.gamestate.world_map.get_tile(nx, ny)
            
            # Encounter Check (Variable)
            import random
            t_info = TERRAIN_DATA.get(tile.type, {"cost": 1, "encounter_rate": 0.1})
            chance = t_info["encounter_rate"]
            
            if random.random() < chance:
                 self.current_enemy = get_random_monster(self.player.level)
                 if self.current_enemy.tier in [EnemyTier.ELITE, EnemyTier.BOSS]:
                     intro = self.narrator.narrate_boss_intro(self.current_enemy)
                     output["text"] = f"You moved to {tile.type.value}.\n⚠️ **{self.current_enemy.name}** ambushes you!\n*{intro}*"
                     output["notifications"].append(f"⚠️ {self.current_enemy.tier.value} Encounter!")
                     return output
                 
                 output["text"] = f"You moved to {tile.type.value}. A **{self.current_enemy.name}** attacks!"
                 return output
            
            output["text"] = f"You travel to the {tile.type.value}."
            return output
            
        output["text"] = "You cannot go that way."
        return output

    def process_turn(self, user_input: str) -> Dict[str, Any]:
        """Main Orchestration method."""
        
        output = {
            "text": "", 
            "image": None, 
            "combat_debug": None, # For Expander
            "notifications": []   # For Toasts
        }
        input_lower = user_input.lower()
        
        # 1. Parse Intent (Very Basic for now)
        if "attack" in input_lower or "test combat" in input_lower:
            if not self.current_enemy:
                # Spawn dynamic enemy
                self.current_enemy = get_random_monster(self.player.level)
                output["text"] += f"A **{self.current_enemy.name}** appears!\n"
                
                # Boss Intro Trigger
                if self.current_enemy.tier in [EnemyTier.ELITE, EnemyTier.BOSS]:
                    intro = self.narrator.narrate_boss_intro(self.current_enemy)
                    output["text"] += f"\n*{intro}*\n"
                    output["notifications"].append(f"⚠️ {self.current_enemy.tier.value} Encounter!")

        elif "flee" in input_lower:
            if not self.current_enemy:
                output["text"] = "There is nothing to flee from."
                return output
            
            import random
            if random.random() < 0.60: # 60% Chance
                # Success
                gold_loss = int(self.player.gold * 0.10)
                self.player.gold -= gold_loss
                t_name = self.current_enemy.name
                self.current_enemy = None
                
                output["text"] = f"You fled from the {t_name}!"
                if gold_loss > 0:
                     output["notifications"].append(f"💨 Lost {gold_loss} gold while running.")
                     output["text"] += f"\n*(You dropped {gold_loss} gold in panic)*"
                return output
            else:
                # Fail
                output["notifications"].append("🚫 Flee Failed!")
                output["text"] += f"**You failed to escape!** The {self.current_enemy.name} attacks you while your back is turned!\n"
                
                # Free Hit (Enemy -> Player)
                # We need a temporary 'weapon' for the enemy since they don't have one?
                # Using simple logic for now or constructing a dummy weapon
                from game.models import Weapon, Rarity
                e_dmg = self.current_enemy.level + 5 # Basic stats
                e_wep = Weapon("Claws", "Natural", Rarity.COMMON, 0, 0, e_dmg) 
                
                result = mechanics.resolve_attack(self.current_enemy, self.player, e_wep, self.gamestate)
                
                # Apply damage
                self.player.current_hp -= result['damage']
                output["text"] += f"\n💥 The enemy deals **{result['damage']} damage**!"
                if result['flavor'] != 'hit':
                     output["text"] += f" ({result['flavor'].upper()})"
                return output 

        # Default fallthrough to mechanic/attack if it was attack
        if "attack" in input_lower or "test combat" in input_lower:
            
            # 2. Mechanics
            result = mechanics.resolve_attack(self.player, self.current_enemy, self.player.equipped_weapon, self.gamestate)
            output["combat_debug"] = result # Pass raw math to UI
            
            # Apply damage (Basic)
            self.current_enemy.current_hp -= result['damage']
            
            # 3. Narrator
            flavor_text = self.narrator.narrate_combat(self.player, self.current_enemy, result)
            
            # Visual Feedback Logic
            flavor = result.get('flavor', 'hit')
            if flavor == "dodge":
                flavor_text = f"💨 **DODGED!** The {self.current_enemy.name} agilely side-steps your attack!"
            elif flavor == "parry": 
                flavor_text = f"⚔️ **PARRIED!** The {self.current_enemy.name} deflects your blow!"
            elif flavor == "wobble":
                flavor_text = f"🛡️ **GLANCE!** Your attack skids harmlessly off their armor."
            
            # Impact Text
            dmg_str = f"**-{result['damage']} HP**"
            if result['damage'] > 0:
                 flavor_text = flavor_text.replace("damage", dmg_str) # Simple highlight
            
            output["text"] += flavor_text
            
            if result['critical_severity']:
                output["notifications"].append(f"🩸 CRITICAL {result['critical_severity']}!")

            # Handle death
            if self.current_enemy.current_hp <= 0 or result['is_fatal']:
                output["text"] += f"\nThe **{self.current_enemy.name}** is slain!"
                
                # Quests
                quest_msgs = QuestManager.check_kill(self.gamestate, self.current_enemy.name)
                output["notifications"].extend(quest_msgs)

                # Loot & XP
                # 0. Gold
                from game.loot import generate_gold_drop
                gold = generate_gold_drop(self.current_enemy.level)
                self.player.gold += gold
                output["notifications"].append(f"💰 Found {gold} Gold!")
                
                # 0.5 XP
                xp_gain = self.current_enemy.level * 50 # Was 15
                if self.current_enemy.tier == EnemyTier.ELITE: xp_gain *= 3
                if self.current_enemy.tier == EnemyTier.BOSS: xp_gain *= 10
                
                leveled = mechanics.award_xp(self.player, xp_gain)
                output["notifications"].append(f"✨ Gained {xp_gain} XP")
                if leveled:
                     output["notifications"].append(f"🆙 LEVEL UP! You are now Level {self.player.level}!")
                
                # 1. Standard Loot
                drops = generate_loot(self.current_enemy.level)
                
                # 2. Boss Specific Loot
                from game.loot import generate_boss_loot
                if self.current_enemy.tier == EnemyTier.BOSS:
                    boss_drops = generate_boss_loot(self.current_enemy.name)
                    drops.extend(boss_drops)

                if drops:
                    from game.models import Rarity
                    loot_lines = []
                    for item in drops:
                        # Loot Juice formatting
                        color = "#ffffff"
                        if item.rarity.value == "Legendary": color = "#ff8000"
                        elif item.rarity.value == "Epic": color = "#a335ee"
                        elif item.rarity.value == "Rare": color = "#0070dd"
                        elif item.rarity.value == "Uncommon": color = "#1eff00"
                        
                        self.player.inventory.append(item)
                        
                        # TOAST for items
                        if item.rarity in [Rarity.EPIC, Rarity.LEGENDARY]:
                             output["notifications"].append(f"🌟 {item.rarity.value} Find: {item.name}")
                             lore = self.narrator.narrate_legendary_find(item)
                             loot_lines.append(f"- <span style='color:{color}'><b>{item.name}</b></span>\n  *{lore}*")
                        else:
                             output["notifications"].append(f"🎁 Found: {item.name}")
                             loot_lines.append(f"- <span style='color:{color}'>{item.name}</span>")
                    
                    output["text"] += "\n\n**Loot Dropped:**\n" + "\n".join(loot_lines)
                
                # Remove enemy
                self.current_enemy = None
        
        else:
            # Generic Narrative
            flavor_text = self.narrator.narrate_generic(user_input, self.gamestate)
            output["text"] += flavor_text
            
        return output
        

        # 4. Check Triggers for Images
        # We analyze the generated text for keywords
        # In a real app, we might ask the LLM to output tags, here we use heuristics
        combined_text = output["text"]
        
        image_prompt = None
        context_key = None
        
        if "New Location" in combined_text or "arrived at" in combined_text.lower():
            image_prompt = f"Fantasy RPG Scene: {combined_text[:100]}" # Truncated prompt
            context_key = "location_" + str(hash(combined_text[:50]))
        elif "Legendary" in combined_text:
            image_prompt = "Legendary Item glowing with power"
            context_key = "loot_legendary_" + str(hash(combined_text[:50]))
            
        if image_prompt:
            output["image"] = self.image_service.generate_image(image_prompt, context_key)
            
        return output

# Usage Example
if __name__ == "__main__":
    game = GameLoop()
    print("Game Started.")
    print(game.process_turn("I look around the gloomy forest."))
    print(game.process_turn("Attack!"))
