
import json
import random
import re
import math
import time
import urllib.request
import urllib.error

# ==========================================
# CONFIGURATION
# ==========================================
API_BASE = "https://www.dnd5eapi.co"
MONSTER_ENDPOINT = "/api/monsters"
SAMPLE_SIZE = 10

def fetch_json(url):
    """Fetches JSON data from the given URL."""
    try:
        with urllib.request.urlopen(url) as response:
            if response.status == 200:
                return json.loads(response.read().decode())
    except urllib.error.URLError as e:
        print(f"# ERROR fetching {url}: {e}")
    return None

def calculate_tier(cr):
    """
    Tier 1 (Weak): CR 0 a 1
    Tier 2 (Medium): CR 2 a 4
    Tier 3 (Strong): CR 5 a 10
    Tier 4 (Elite): CR 11 a 16
    Tier 5 (Boss): CR 17+
    """
    if cr < 2: return 1
    if cr <= 4: return 2
    if cr <= 10: return 3
    if cr <= 16: return 4
    return 5

def parse_dice_average(dice_str):
    """
    Parses '2d6+3' to calculate average.
    Avg = Bonus + Sum(NumDice * (Faces+1)/2)
    """
    if not dice_str: return 0
    
    # Remove whitespace
    dice_str = dice_str.replace(" ", "")
    
    # Check for direct integer
    if re.match(r'^\d+$', dice_str):
        return int(dice_str)
        
    # Regex for XdY+Z or XdY-Z
    # Group 1: NumDice, Group 2: Faces, Group 3: Modifier (optional)
    match = re.match(r'(\d+)d(\d+)([+-]\d+)?', dice_str)
    
    if match:
        num = int(match.group(1))
        faces = int(match.group(2))
        mod_str = match.group(3)
        mod = int(mod_str) if mod_str else 0
        
        avg_roll = (faces + 1) / 2
        total = mod + (num * avg_roll)
        return total
        
    return 0

def convert_monster(data):
    """
    Converts 5e JSON data to RPG d100 stats.
    """
    name = data.get("name", "Unknown")
    cr = data.get("challenge_rating", 0.0)
    
    # 1. Tier
    tier = calculate_tier(cr)
    
    # 2. Defensive Bonus (AC -> DB)
    # AC is sometimes a list in new API versions
    ac_raw = data.get("armor_class", 10)
    ac_val = 10
    
    if isinstance(ac_raw, list) and len(ac_raw) > 0:
        # e.g. [{'type': 'armor', 'value': 18}]
        ac_val = ac_raw[0].get("value", 10)
    elif isinstance(ac_raw, (int, float)):
        ac_val = ac_raw
        
    # Formula: DB = ((AC - 10) * 5) + (Tier * 5)
    db = int(((ac_val - 10) * 5) + (tier * 5))
    db = max(0, db)
    
    # 3. Max HP
    # Formula: HP_5e * 6 (Boss * 1.5)
    hp_5e = data.get("hit_points", 10)
    max_hp = hp_5e * 6
    if tier == 5:
        max_hp = int(max_hp * 1.5)
        
    # 4. Damage
    # Find first action with damage
    actions = data.get("actions", [])
    avg_dmg_5e = 0
    damage_dice_str = "1d4" # Default
    
    for action in actions:
        # Look for damage field
        if "damage" in action and action["damage"]:
            # Usually a list of damage types
            dmg_entry = action["damage"][0]
            if "damage_dice" in dmg_entry:
                damage_dice_str = dmg_entry["damage_dice"]
                avg_dmg_5e = parse_dice_average(damage_dice_str)
                break
                
    # Fallback if no dice found but attack_bonus exists? No, just default
    if avg_dmg_5e == 0:
        avg_dmg_5e = 3 # ~1d6
        
    # Formula: Avg_5e * 4
    damage = int(avg_dmg_5e * 4)
    
    # 5. Attributes (Rough scale mapping 10 -> 50)
    s = data.get("strength", 10) * 5
    a = data.get("dexterity", 10) * 5
    c = data.get("constitution", 10) * 5
    i = data.get("intelligence", 10) * 5
    
    # 6. XP Reward (Rough)
    # d100 systems often use 50-100 xp for easy mobs, thousands for bosses
    # 5e XP is exponential. Let's scale simpler: Tier * 100 + CR * 20
    xp = int((tier * 100) + (cr * 50))
    
    return {
        "name": name,
        "cr": cr,
        "tier": tier,
        "hp": max_hp,
        "db": db,
        "damage": damage,
        "attributes": {"STR": s, "AGI": a, "CON": c, "INT": i},
        "xp": xp
    }

def main():
    print("# ------------------------------------------")
    print("# D&D 5e to RPG d100 Importer Tool")
    print(f"# Fetching {SAMPLE_SIZE} random monsters...")
    print("# ------------------------------------------\n")
    
    # 1. Get List
    index_data = fetch_json(API_BASE + MONSTER_ENDPOINT)
    if not index_data:
        print("Failed to fetch monster list.")
        return
        
    all_monsters = index_data.get("results", [])
    if not all_monsters:
        print("No monsters found in list.")
        return
        
    # 2. Sample
    sample = random.sample(all_monsters, SAMPLE_SIZE)
    
    # 3. Process
    print("ENEMIES_DATA_IMPORTED = {")
    
    for mon in sample:
        url = API_BASE + mon["url"]
        details = fetch_json(url)
        
        if details:
            stats = convert_monster(details)
            
            # Create a valid Python Key
            key_name = stats["name"].upper().replace(" ", "_").replace("-", "_").replace("'", "")
            
            # Format output
            print(f'    "{key_name}": {{')
            print(f'        "name": "{stats["name"]}",')
            print(f'        "tier": {stats["tier"]}, # CR {stats["cr"]}')
            print(f'        "hp": {stats["hp"]},')
            print(f'        "max_hp": {stats["hp"]},')
            print(f'        "defensive_bonus": {stats["db"]},')
            print(f'        "damage": {stats["damage"]},')
            print(f'        "xp_reward": {stats["xp"]},')
            print(f'        "attributes": {{')
            print(f'            "strength": {stats["attributes"]["STR"]},')
            print(f'            "agility": {stats["attributes"]["AGI"]},')
            print(f'            "constitution": {stats["attributes"]["CON"]},')
            print(f'            "intelligence": {stats["attributes"]["INT"]}')
            print(f'        }},')
            print(f'        "desc": "Imported from 5e (CR {stats["cr"]})"')
            print(f'    }},')
            
            # Politeness delay
            time.sleep(0.2)
            
    print("}")
    print("\n# Import Complete. Copy the dictionary above into game/bestiary.py")

if __name__ == "__main__":
    main()
