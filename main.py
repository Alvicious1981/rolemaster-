import sys
import random
from game.narrator import GameLoop
from game import mechanics
from game.persistence import SaveManager
from game.models import Character

# --- HELPER FUNCTIONS ---

def print_separator():
    print("-" * 60)

def get_valid_input(prompt: str, options: list = None, allow_empty: bool = False) -> str:
    """Helper to validate user input."""
    while True:
        user_input = input(prompt).strip()
        if not user_input and not allow_empty:
            print("Input cannot be empty.")
            continue
        
        if options:
            if user_input.lower() not in [o.lower() for o in options]:
                print(f"Invalid choice. Options: {', '.join(options)}")
                continue
                
        return user_input

def handle_level_up(player: Character):
    """Menu to spend Development Points."""
    print_separator()
    print(f"*** LEVEL UP! You are now Level {player.level} ***")
    print(f"You have {player.development_points} Development Points (DP).")
    
    while player.development_points > 0:
        print(f"\nDP Remaining: {player.development_points}")
        print("Choose upgrade category:")
        print("[1] Attribute (Cost 1)")
        print("[2] Skill (Cost 1)")
        print("[3] Done (Save remaining points)")
        
        choice = input("Choice > ").strip()
        
        if choice == '1':
            stat = input("Enter Attribute name (e.g., strength, agility): ").lower()
            msg = mechanics.spend_dp(player, 'stat', stat)
            print(f"Result: {msg}")
            
        elif choice == '2':
            skill = input("Enter Skill/Weapon name (e.g., Longsword, Stealth): ").title()
            msg = mechanics.spend_dp(player, 'skill', skill)
            print(f"Result: {msg}")
            
        elif choice == '3':
            break
        else:
            print("Invalid choice.")
    print_separator()

# --- MAIN GAME FLOW ---

def character_creation_phase(game: GameLoop):    
    print("Welcome to character creation!")
    name = get_valid_input("Enter your character's name: ", allow_empty=True)
    if not name: name = "Wanderer"
    
    print("\nDescribe your character's background.")
    background = get_valid_input("Background: ", allow_empty=False)
    
    print("\nChoose a Profession: [Fighter, Thief, Mage, Ranger, Cleric]")
    profession_options = ["Fighter", "Thief", "Mage", "Ranger", "Cleric"]
    profession = get_valid_input("Profession: ", options=profession_options)
    
    print("\nRolling Attributes (10d100)...")
    stats = mechanics.generate_attributes()
    
    # Apply to Player
    game.player.name = name
    game.player.profession = profession
    game.player.attributes = stats
    game.player.titles.append(f"Background: {background}")
    
    # Calculate derived stats
    game.player.max_hp = mechanics.calculate_max_hp(stats.constitution, ranks=1)
    game.player.current_hp = game.player.max_hp
    game.player.max_pp = 2 + (stats.intelligence // 20) # Basic mana pool
    game.player.current_pp = game.player.max_pp
    
    print(f"\nCharacter Created: {name} the {profession}")
    print(f"HP: {game.player.max_hp} | PP: {game.player.max_pp}")
    print_separator()
    
    return background

def run_game():
    game_loop = GameLoop()
    save_manager = SaveManager()
    
    # 0. Load Option
    print_separator()
    print("Welcome to the AI-Driven RPG (Python Edition)")
    print_separator()
    
    loaded = False
    choice = get_valid_input("Load previous game? (y/n): ", options=['y', 'n', 'yes', 'no'])
    if choice.lower().startswith('y'):
        gs, pl = save_manager.load_game()
        if gs and pl:
            game_loop.gamestate = gs
            game_loop.player = pl
            loaded = True
            print("Game Loaded. Welcome back.")
        else:
            print("Load failed. Starting new game.")
    
    if not loaded:
        background = character_creation_phase(game_loop)
        # Generate generic intro
        intro_prompt = f"The player is {game_loop.player.name}, a {game_loop.player.profession}. Background: {background}. Start the adventure."
        print("\nGenerating Intro...")
        print(game_loop.narrator.narrate_generic(intro_prompt, game_loop.gamestate))
    
    # MAIN LOOP
    while True:
        try:
            print("\n")
            player = game_loop.player
            
            # Status Bar
            print(f"[{player.name} Lvl {player.level}] HP: {player.current_hp}/{player.max_hp} | PP: {player.current_pp}/{player.max_pp} | XP: {player.current_xp}")
            if player.status_effects:
                print(f"Status: {', '.join(player.status_effects)}")
            
            user_input = get_valid_input("You > ", allow_empty=False)
            input_lower = user_input.lower()
            
            # --- META COMMANDS ---
            if input_lower in ['quit', 'exit']:
                if get_valid_input("Save? (y/n): ", options=['y','n']).lower() == 'y':
                    save_manager.save_game(game_loop.gamestate, player)
                break
                
            if input_lower == 'save':
                save_manager.save_game(game_loop.gamestate, player)
                continue
            
            if input_lower in ['stats', 'sheet']:
                p = player
                print_separator()
                print(f"Name: {p.name} | Class: {p.profession}")
                print(f"STR: {p.attributes.strength} | AGI: {p.attributes.agility} | INT: {p.attributes.intelligence}")
                print(f"Equipped: {p.equipped_weapon.name if p.equipped_weapon else 'Fist'} | Armor AT: {p.armor_type}")
                print("Inventory:", [i.name for i in p.inventory])
                print_separator()
                continue

            # --- GAME MECHANICS COMMANDS ---
            
            # 1. CAST SPELL
            if input_lower.startswith("cast"):
                # Simple prompt flow
                print("Available Laws: Fire Law, Nature's Way, Spirit Mastery")
                law = input("Enter Law Name: ").strip() # Exact match needed based on spells.py
                try:
                    lvl = int(input("Enter Spell Level (1, 3, 5, 10): "))
                    # Target logic is simplified (target current enemy or self)
                    target = game_loop.current_enemy if game_loop.current_enemy else player
                    
                    result = mechanics.cast_spell(player, target, law, lvl)
                    print_separator()
                    print(result['message'])
                    if result['success'] and result.get('damage', 0) > 0 and game_loop.current_enemy:
                        game_loop.current_enemy.current_hp -= result['damage']
                        print(f"Enemy takes {result['damage']} damage!")
                    print_separator()
                except ValueError:
                    print("Invalid level.")
                continue

            # 2. EQUIP ITEM
            if input_lower.startswith("equip"):
                item_name = input("Item name to equip: ").strip()
                # Find item in inventory
                found = next((i for i in player.inventory if i.name.lower() == item_name.lower()), None)
                if found:
                    msg = mechanics.equip_item(player, found)
                    print(msg)
                else:
                    print("Item not found in inventory.")
                continue

            # --- NARRATIVE/COMBAT ---
            # If not a command, send to Game Loop (Narrator/Combat)
            output = game_loop.process_turn(user_input)
            print_separator()
            print(output["text"])
            if output["image"]:
                print(f"\n[DISPLAY IMAGE: {output['image']}]")
            print_separator()
            
            # --- END OF TURN MAINTENANCE (CRITICAL) ---
            
            # 1. Check XP / Kill
            if game_loop.current_enemy and game_loop.current_enemy.current_hp <= 0:
                print(f"*** {game_loop.current_enemy.name} Defeated! ***")
                xp_gain = random.randint(50, 150) * game_loop.current_enemy.level
                print(f"You gain {xp_gain} XP.")
                
                if mechanics.award_xp(player, xp_gain):
                    handle_level_up(player)
                
                game_loop.current_enemy = None # Clear enemy
            
            # 2. Process Status Effects (Bleeding, etc.)
            status_msgs = mechanics.process_end_of_turn(game_loop.gamestate, player)
            if status_msgs:
                print("\n[STATUS EFFECTS]:")
                for msg in status_msgs:
                    print(f" > {msg}")
            
            # 3. Check Player Death
            if player.current_hp <= 0:
                print("\n*** YOU HAVE DIED ***")
                # Implement Fate Point logic here if desired
                break

        except KeyboardInterrupt:
            break

if __name__ == "__main__":
    run_game()