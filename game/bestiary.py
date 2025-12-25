import random
import copy
from typing import Dict, List, Optional
from game.models import Character, Stats, Weapon, Armor, Rarity, EnemyTier

# Templates
def create_template(name, race, profession, level, hp, weapon_name, damage, armor_type, def_bonus) -> Character:
    c = Character(name=name, race=race, profession=profession, level=level)
    c.max_hp = hp
    c.current_hp = hp
    c.attributes = Stats() # Default 50s
    
    # Weapon
    w = Weapon(name=weapon_name, description="Standard issue", rarity=Rarity.COMMON, value=5, weight=5, damage=damage)
    c.equipped_weapon = w
    
    # Armor
    c.armor_type = armor_type
    c.defensive_bonus = def_bonus
    
    return c

GOBLIN_WARRIOR = create_template("Goblin Warrior", "Goblin", "Fighter", 1, 15, "Rusty Scimitar", 5, 5, 5)
ORC_BERSERKER = create_template("Orc Berserker", "Orc", "Fighter", 3, 40, "Great Axe", 10, 8, 10)
WOLF = create_template("Dire Wolf", "Animal", "Fighter", 2, 25, "Fangs", 6, 3, 15)
DARK_CULTIST = create_template("Dark Cultist", "Human", "Mage", 4, 30, "Sacrificial Dagger", 4, 1, 20)

# --- NEW BOSS TEMPLATES ---
# 1. THE CRIMSON WEAVER (Arachnid/Blood Horror)
CRIMSON_WEAVER = create_template("Crimson Weaver", "Monstrosity", "Hunter", 8, 85, "Serrated Mandibles", 14, 4, 35)
CRIMSON_WEAVER.titles = [
    "The Blood-Silk Architect",
    "A nightmarish arachnid that constructs webs from the extracted veins of its prey. It waits in the center of a pulsating red labyrinth."
]

# 2. CORPSE AMALGAM (Undead/Body Horror)
CORPSE_AMALGAM = create_template("Corpse Amalgam", "Undead", "Berserker", 10, 120, "Crushing Limbs", 18, 5, 25)
CORPSE_AMALGAM.titles = [
    "The Screaming Legion",
    "A rolling mound of fused flesh, rotting limbs, and weeping faces. Every strike silences a voice, but another screams louder."
]

# 3. VOID SENTINEL (Cosmic/Eldritch)
VOID_SENTINEL = create_template("Void Sentinel", "Construct", "Guardian", 12, 150, "Null-Blade", 22, 10, 50)
VOID_SENTINEL.titles = [
    "Warden of the Empty Dark",
    "Towering animate armor filled not with a body, but with the freezing vacuum of space. Looking into its visor invites madness."
]

# 4. ROTTING COLOSSUS (Plague/Decay)
ROTTING_COLOSSUS = create_template("Rotting Colossus", "Giant", "Fighter", 11, 140, "Plague Censer", 16, 2, 60)
ROTTING_COLOSSUS.titles = [
    "Herald of Decay",
    "A hulking giant whose flesh bloats with pressurized rot. Toxic fumes leak from its pores, choking all life nearby."
]

# 5. WHISPERING SHADE (Spectral/Psychological)
WHISPERING_SHADE = create_template("Whispering Shade", "Spirit", "Assassin", 9, 70, "Shadow Touch", 25, 1, 40)
WHISPERING_SHADE.titles = [
    "The Mirror of Ruin",
    "A flickering shadow that assumes the twisted visage of its observer. It whispers your past failures as it reaches for your throat."
]

MONSTER_TEMPLATES = [
    GOBLIN_WARRIOR, WOLF, ORC_BERSERKER, DARK_CULTIST,
    CRIMSON_WEAVER, CORPSE_AMALGAM, VOID_SENTINEL, ROTTING_COLOSSUS, WHISPERING_SHADE
]

def scale_enemy(template: Character, target_level: int, tier: EnemyTier) -> Character:
    monster = copy.deepcopy(template)
    monster.level = target_level
    monster.tier = tier
    
    # Base Scaling Factor (Level diff)
    level_diff = max(0, target_level - template.level)
    hp_growth = level_diff * 5
    
    # Tier Multipliers
    tier_mult = 1.0
    prefix = ""
    
    if tier == EnemyTier.WEAK:
        tier_mult = 0.8
        monster.defensive_bonus -= 10
        prefix = "Weak "
    elif tier == EnemyTier.MEDIUM:
        tier_mult = 1.0
    elif tier == EnemyTier.STRONG:
        tier_mult = 1.5
        monster.defensive_bonus += 10
        monster.equipped_weapon.damage += 5
        prefix = "Strong "
    elif tier == EnemyTier.ELITE:
        tier_mult = 2.5
        monster.defensive_bonus += 25
        monster.equipped_weapon.damage += 10
        prefix = "Elite "
    elif tier == EnemyTier.BOSS:
        tier_mult = 5.0
        monster.defensive_bonus += 40
        monster.equipped_weapon.damage += 20
        prefix = "Boss "
        
    # Apply Scaling
    monster.max_hp = int((monster.max_hp + hp_growth) * tier_mult)
    monster.current_hp = monster.max_hp
    monster.name = f"{prefix}{monster.name}"
    
    return monster

def get_random_monster(player_level: int) -> Character:
    """Returns a procedurally generated monster."""
    
    # 1. Select Template (Naive: Any for now, could act on player level)
    # Filter templates that are roughly near player level to avoid Level 1 fighting Dragons
    # For now, simplistic random.
    template = random.choice(MONSTER_TEMPLATES)
    
    # 2. Determine Tier (Weighted)
    roll = random.random()
    if roll < 0.50: tier = EnemyTier.WEAK
    elif roll < 0.80: tier = EnemyTier.MEDIUM
    elif roll < 0.95: tier = EnemyTier.STRONG
    elif roll < 0.99: tier = EnemyTier.ELITE
    else: tier = EnemyTier.BOSS
    
    # 3. Scale and Return
    return scale_enemy(template, player_level, tier)
