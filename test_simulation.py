import random
import traceback
from collections import defaultdict
from game.narrator import GameLoop
from game.models import EnemyTier, Rarity

def run_simulation(turns=50):
    print(f"🤖 Starting Headless Simulation ({turns} turns)...")
    
    try:
        # 1. Setup
        game = GameLoop()
        # Ensure fresh start
        game.player.name = "SimBot_v1"
        game.player.profession = "Warrior"
        game.player.gold = 100
        game.player.current_hp = game.player.max_hp
        
        # Tracking
        stats = {
            "kills": defaultdict(int),
            "loot_rarities": defaultdict(int),
            "legendaries": [],
            "deaths": 0,
            "gold_spent_healing": 0
        }
        
        for turn in range(1, turns + 1):
            if game.player.current_hp <= 0:
                print(f"💀 Died on Turn {turn}!")
                stats["deaths"] += 1
                break
                
            # --- ACTION PHASE ---
            
            # A. Combat
            if game.current_enemy:
                enemy_ref = game.current_enemy # Cache for stats
                old_inv_len = len(game.player.inventory)
                
                # Attack!
                res = game.process_turn("attack")
                
                if game.current_enemy is None:
                    # Kill confirmed
                    stats["kills"][enemy_ref.tier.value] += 1
                    
                    # Track Loot
                    new_inv_len = len(game.player.inventory)
                    if new_inv_len > old_inv_len:
                        for i in range(old_inv_len, new_inv_len):
                            item = game.player.inventory[i]
                            stats["loot_rarities"][item.rarity.value] += 1
                            if item.rarity == Rarity.LEGENDARY:
                                stats["legendaries"].append(f"{item.name} (Turn {turn})")
            
            # B. City / Healing
            elif game.gamestate.world_map:
                # Check current tile
                tile = game.gamestate.world_map.get_tile(game.gamestate.player_x, game.gamestate.player_y)
                if tile and tile.type.value == "City":
                    if game.player.current_hp < (game.player.max_hp * 0.30):
                        cost = 50
                        if game.player.gold >= cost:
                            game.player.gold -= cost
                            game.player.current_hp = game.player.max_hp
                            stats["gold_spent_healing"] += cost
                            print(f"🏥 Turn {turn}: Bot bought healing.")
            
            # C. Exploration (Move)
            if not game.current_enemy:
                # Random Walk
                dx, dy = random.choice([(0,1), (0,-1), (1,0), (-1,0)])
                res = game.try_move(dx, dy)
                # If hit a wall, just wait (no-op)
                
            # --- MAINTENANCE PHASE ---
            
            # D. Level Up / Attributes
            if game.player.development_points > 0:
                game.player.attributes.strength += 1
                game.player.development_points -= 1
                # print(f"💪 Turn {turn}: Upgraded Strength to {game.player.attributes.strength}")
                
            # E. Loot / Auto-Equip
            # Check inventory for better weapons (Simple DPS check)
            current_wep_dmg = game.player.equipped_weapon.damage if game.player.equipped_weapon else 0
            best_wep = game.player.equipped_weapon
            
            for item in game.player.inventory:
                # Auto Equip Weapon
                if item.__class__.__name__ == "Weapon":
                    if item.damage > current_wep_dmg:
                        best_wep = item
                        current_wep_dmg = item.damage
            
            if best_wep != game.player.equipped_weapon:
                 game.player.equipped_weapon = best_wep
                 print(f"⚔️ Turn {turn}: Auto-equipped {best_wep.name} ({best_wep.damage} dmg)")

        # --- REPORT ---
        print("\n" + "="*40)
        print(f"🤖 DEEP DIVE SIMULATION REPORT ({turns} turns)")
        print("="*40)
        print(f"Survivor:  {game.player.name} (Lvl {game.player.level} {game.player.profession})")
        print(f"Health:    {game.player.current_hp}/{game.player.max_hp} HP")
        print(f"Wealth:    {game.player.gold} Gold")
        print(f"Power:     {game.player.attributes.strength} STR | Wep: {game.player.equipped_weapon.name} ({game.player.equipped_weapon.damage} dmg)")
        print("-" * 20)
        print(f"💀 ENEMIES VANQUISHED:")
        total_kills = sum(stats['kills'].values())
        print(f"   Total: {total_kills}")
        for k, v in stats["kills"].items():
            print(f"   - {k}: {v}")
        print("-" * 20)
        print(f"🎁 LOOT ACQUIRED:")
        total_loot = sum(stats['loot_rarities'].values())
        print(f"   Total Drops: {total_loot}")
        for k, v in stats["loot_rarities"].items():
             pct = (v / total_loot * 100) if total_loot > 0 else 0
             print(f"   - {k}: {v} ({pct:.1f}%)")
        print("-" * 20)
        print(f"🌟 LEGENDARIES ({len(stats['legendaries'])}):")
        for l in stats["legendaries"]:
            print(f"   - {l}")
        print("="*40)
        
    except Exception as e:
        print("\n🔥 CRITICAL FAILURE 🔥")
        print(traceback.format_exc())

if __name__ == "__main__":
    run_simulation(turns=500)
