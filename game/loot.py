import random
from typing import List, Optional
from game.models import Item, Weapon, Armor, Consumable, Rarity, Affix

WEAPON_NAMES = ["Longsword", "Shortsword", "Battle Axe", "Mace", "Dagger", "Spear", "Warhammer", "Greatsword"]
ARMOR_NAMES = ["Leather Jerkin", "Chainmail", "Breastplate", "Robes", "Shield", "Plate Helm"]

ADJECTIVES = {
    Rarity.COMMON: ["Old", "Rusty", "Basic", "Sturdy", "Simple"],
    Rarity.UNCOMMON: ["Fine", "Sharp", "Balanced", "Heavy", "Polished"],
    Rarity.RARE: ["Masterwork", "Ornate", "Savage", "Brutal", "Glittering"],
    Rarity.EPIC: ["Heroic", "Ancient", "Runed", "Glowing", "Ethereal"],
    Rarity.LEGENDARY: ["Godly", "Eternal", "Soul-forged", "Mythic", "Celestial"]
}

# --- UNIQUE BOSS ITEMS ---
def _create_unique_weapon(name, desc, dmg, val):
    return Weapon(name=name, description=desc, rarity=Rarity.LEGENDARY, value=val, weight=5, damage=dmg)

def _create_unique_armor(name, desc, db, val):
    return Armor(name=name, description=desc, rarity=Rarity.LEGENDARY, value=val, weight=10, armor_type=5, defensive_bonus=db)

# --- LEGENDARY ARSENAL (Narrative Content) ---
LEGENDARY_ARSENAL = [
    {
        "id": "weapon_legendary_01",
        "name": "Elegía del Astrónomo Ciego",
        "desc": "Un espadón de hierro meteórico que absorbe la luz. Runas pulsan como un corazón moribundo.",
        "lore": "Se dice que fue forjada con los restos de una estrella que se negó a morir. Su creador, un astrónomo enloquecido, se arrancó los ojos para no ver nada más que la oscuridad del vacío que el arma prometía.",
        "damage": 55, "value": 6000, "weight": 12, "effect": "Void Damage (Chance to Blind)"
    },
    {
        "id": "weapon_legendary_02",
        "name": "Colmillo de la Madre de la Plaga",
        "desc": "Daga de hueso poroso que supura un líquido negro. Se escuchan zumbidos de moscas.",
        "lore": "Fragmento extraído del cadáver de la primera bestia enferma. Quienes la empuñan dicen escuchar zumbidos de moscas dentro de sus cabezas, susurrando secretos de putrefacción.",
        "damage": 40, "value": 5500, "weight": 2, "effect": "Toxic Exploding Poison"
    },
    {
        "id": "weapon_legendary_03",
        "name": "Martillo del Penitente Silencioso",
        "desc": "Masa con una jaula oxidada que contiene un cráneo gritando en silencio.",
        "lore": "Perteneció a un inquisidor que juró purgar el pecado a través del dolor. Al final, se dio cuenta de que él era el mayor pecador y se encerró a sí mismo en su propia arma.",
        "damage": 65, "value": 6500, "weight": 18, "effect": "Stuns on Crit (Drains Sanity)"
    },
    {
        "id": "weapon_legendary_04",
        "name": "Látigo de Vértebras de Santo",
        "desc": "Látigo de vértebras humanas y tendones plateados. Suena como huesos rotos.",
        "lore": "Reliquia blasfema construida con la columna vertebral de un santo. Su martirio no trajo salvación, solo una agonía eterna que ahora sirve como herramienta de castigo.",
        "damage": 48, "value": 5800, "weight": 4, "effect": "High Bleed & Reach"
    },
    {
        "id": "weapon_legendary_05",
        "name": "Bastón de la Llama Fatuus",
        "desc": "Rama carbonizada con una llama que congela el aire.",
        "lore": "Encontrado en las ruinas de una ciudad consumida por fuego frío. Canaliza las almas de aquellos que murieron sin saber que estaban muertos.",
        "damage": 52, "value": 7000, "weight": 6, "effect": "Frost/Soul Damage (Reduces Res)"
    }
]

# --- CONSUMABLES DATA (Narrative) ---
CONSUMABLES_DATA = [
  {
    "id": "consumable_bleed_01",
    "name": "Musgo de Coagulación Gris",
    "visual_description": "Musgo seco que huele a hierro. Crece en gargantas de ahorcados.",
    "logical_use": "Cura Sangrado.",
    "effect_type": "cure_status",
    "target_status": "bleeding",
    "value": 50, "weight": 0.2
  },
  {
    "id": "consumable_weak_01",
    "name": "Médula de Bestia Hervida",
    "visual_description": "Frasco con sustancia gelatinosa que pulsa levemente.",
    "logical_use": "Cura Debilitado.",
    "effect_type": "cure_status",
    "target_status": "weakened",
    "value": 75, "weight": 0.5
  },
  {
    "id": "consumable_stun_01",
    "name": "Sales de la Vigilia Eterna",
    "visual_description": "Cristales violetas que emanan vapor irritante.",
    "logical_use": "Previene Aturdimiento (3 turnos).",
    "effect_type": "buff_immunity",
    "target_status": "stunned",
    "duration": 3,
    "value": 100, "weight": 0.1
  },
  {
    "id": "consumable_blind_hp_01",
    "name": "Lágrima de Icor Luminoso",
    "visual_description": "Líquido brillante revelador.",
    "logical_use": "Cura HP + Ceguera.",
    "effect_type": "hybrid_heal_cure",
    "target_status": "blinded",
    "heal_amount": 25,
    "value": 150, "weight": 0.1
  }
]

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
    
    # 4. Generate Item
    # Roll for Item Type
    # 40% Consumable (Buffed from 25%)
    # 20% Crafting Material
    # 40% Equipment
    roll_type = random.random()
    
    if roll_type < 0.40 and "CONSUMABLES_DATA" in globals():
         data = random.choice(CONSUMABLES_DATA)
         return Consumable(
             name=data["name"],
             description=f"{data['visual_description']} ({data['logical_use']})",
             rarity=Rarity.COMMON,
             value=data["value"],
             weight=data.get("weight", 0.5),
             effect_type=data["effect_type"],
             target_status=data.get("target_status"),
             duration=data.get("duration", 0),
             heal_amount=data.get("heal_amount", 0)
         )

    elif roll_type < 0.60: # 20% chance for crafting material (0.40 to 0.60)
        # Crafting Material
        # For now, we'll use a simple list as MATERIAL_DATA is not defined
        materials = ["Iron Ore", "Leather", "Red Herb", "Water Vial", "Wood"]
        mat_name = random.choice(materials)
        return Item(name=mat_name, description="Crafting material.", rarity=Rarity.COMMON, value=2, weight=0.5)
             
    # Fallback to Gear (Weapon/Armor)
    # 3. Type Selection
    if rarity == Rarity.LEGENDARY:
        # High chance to pick from the specific Legendary Arsenal
        if random.random() < 0.70:
            data = random.choice(LEGENDARY_ARSENAL)
            # Create Weapon from dict data
            # Map 'effect' to description extension for now as requested
            full_desc = f"{data['desc']} Effect: {data['effect']}"
            wep = Weapon(name=data['name'], description=full_desc, rarity=Rarity.LEGENDARY, value=data['value'], weight=data['weight'], damage=data['damage'])
            # Attach lore dynamically for narrator
            wep.lore = data['lore']
            return wep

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
