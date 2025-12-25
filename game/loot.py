import random
from typing import List, Optional
from game.models import Item, Weapon, Armor, Rarity, Affix

WEAPON_NAMES = ["Longsword", "Shortsword", "Battle Axe", "Mace", "Dagger", "Spear", "Warhammer", "Greatsword"]
ARMOR_NAMES = ["Leather Jerkin", "Chainmail", "Breastplate", "Robes", "Shield", "Plate Helm"]

ADJECTIVES = {
    Rarity.COMMON: ["Old", "Rusty", "Basic", "Sturdy", "Simple"],
    Rarity.UNCOMMON: ["Fine", "Sharp", "Balanced", "Heavy", "Polished"],
    Rarity.EPIC: ["Heroic", "Ancient", "Runed", "Glowing", "Ethereal"],
    Rarity.LEGENDARY: ["Godly", "Eternal", "Soul-forged", "Mythic", "Celestial"]
}

# --- UNIQUE BOSS ITEMS ---
def _create_unique_weapon(name, desc, dmg, val):
    return Weapon(name=name, description=desc, rarity=Rarity.LEGENDARY, value=val, weight=5, damage=dmg)

def _create_unique_armor(name, desc, db, val):
    return Armor(name=name, description=desc, rarity=Rarity.LEGENDARY, value=val, weight=10, armor_type=5, defensive_bonus=db)

BOSS_LOOT_TABLE = {
    "Crimson Weaver": _create_unique_weapon("Fang of the Weaver", "A dagger dripping with eternal venom.", 45, 5000),
    "Corpse Amalgam": _create_unique_armor("Flesh-Fused Plate", "Armor that pulses with a dark heartbeat.", 35, 4500),
    "Void Sentinel": _create_unique_weapon("Voidblade", "A sword reflecting the emptiness of space.", 60, 8000),
    "Rotting Colossus": _create_unique_weapon("Pestilence Flail", "A heavy weapon leaking toxic gas.", 55, 6000),
    "Whispering Shade": _create_unique_armor("Shroud of Whispers", "Robes that seem to vanish in direct light.", 25, 7000)
}

def generate_boss_loot(boss_name: str) -> List[Item]:
    """Returns unique loot for specific bosses."""
    # Handle prefix "Boss " if present
    clean_name = boss_name.replace("Boss ", "")
    item = BOSS_LOOT_TABLE.get(clean_name)
    if item:
        return [item]
    return []

def generate_gold_drop(level: int) -> int:
    """Calculates gold drop based on level and randomness."""
    base = level * 10
    variance = random.randint(-5, 10)
    base = level * 10
    variance = random.randint(-5, 10)
    return max(1, base + variance)
    
def gamble_item(level: int) -> Item:
    """Guaranteed item generation for shop."""
    # Force drop by bypassing the check in generate_loot logic.
    # Reuse logic? Code duplication or refactor?
    # Refactor internal helper _create_loot_item(level)
    return _create_loot_item(level)
    
def _create_loot_item(level: int) -> Item:
    """Internal helper to create a single item."""
    # 2. Determine Rarity (Weighted - slightly better for gambling)
    roll = random.random()
    if roll < 0.50: rarity = Rarity.COMMON
    elif roll < 0.80: rarity = Rarity.UNCOMMON
    elif roll < 0.95: rarity = Rarity.RARE
    elif roll < 0.99: rarity = Rarity.EPIC
    else: rarity = Rarity.LEGENDARY
    
    # 3. Type Selection
    is_weapon = random.choice([True, False])
    adj = random.choice(ADJECTIVES[rarity])
    
    # Scaling Multipliers
    mult = 1.0
    if rarity == Rarity.UNCOMMON: mult = 1.2
    elif rarity == Rarity.RARE: mult = 1.5
    elif rarity == Rarity.EPIC: mult = 2.0
    elif rarity == Rarity.LEGENDARY: mult = 3.0
    
    if is_weapon:
        base_name = random.choice(WEAPON_NAMES)
        name = f"{adj} {base_name}"
        
        # Base Calc
        base_dmg = random.randint(5, 12) + level
        final_dmg = int(base_dmg * mult)
        
        # Value
        val = int(level * 10 * mult)
        
        item = Weapon(name=name, description=f"A {rarity.value} weapon.", rarity=rarity, value=val, weight=random.randint(2,8), damage=final_dmg)
        
    else:
        base_name = random.choice(ARMOR_NAMES)
        name = f"{adj} {base_name}"
        
        # Base Calc
        at = random.randint(1, 20) # Simplistic AT
        base_db = random.randint(0, 5) + (level // 2)
        final_db = int(base_db * mult)
        
        if rarity == Rarity.LEGENDARY: final_db += 15
        
        val = int(level * 10 * mult)
        
        item = Armor(name=name, description=f"A {rarity.value} armor.", rarity=rarity, value=val, weight=random.randint(5,15), armor_type=at, defensive_bonus=final_db)
        
    return item

def generate_loot(level: int) -> List[Item]:
    """Generates loot based on level with advanced scaling."""
    drops = []
    
    # 1. Drop Chance (Base 40%)
    if random.random() > 0.40:
        return drops
        
    item = _create_loot_item(level)
    drops.append(item)
    return drops
