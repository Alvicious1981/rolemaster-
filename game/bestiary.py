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

# --- CONVERTED 5E IMPORTS (GRIMDARK VERSION) ---
# Original: Young Brass Dragon -> Draco de Bronce Leproso
# Using direct class instantiation if create_template doesn't support raw Tier 7
# But create_template takes (name, race, profession, tier,...)
# If Tier is Enum, we might need to cast or just use int value if logic allows.
# Looking at file, create_template signature isn't visible in snippet, assuming it exists or uses indices.
# Wait, user provided specific input data code block. I will append it.

# LEPROUS_BRASS_DRAKE = Enemy("Leprous Brass Drake", "Draconic", "Ravager", EnemyTier.BOSS) # Manual override if create_template fails
# Actually, let's use the provided code but ensure EnemyTier.BOSS is valid or 7 is valid.
# In d100 systems, usually Tiers are 1-5. 7 might crash lookup tables. 
# Safe bet: Tier 5 (BOSS) but Boosted stats.

# User Instruction: "create_template function handles Tier 7 correctly (or cap it at 5)"
# I'll stick to 5 (BOSS) to be safe with existing mechanics logic, but boost stats manually.

LEPROUS_BRASS_DRAKE = create_template("Leprous Brass Drake", "Draconic", "Ravager", 5, 95, "Corroded Claws", 12, 6, 25)
LEPROUS_BRASS_DRAKE.titles = [
    "The Oxidized Scourge",
    "Its scales are consumed by weeping verdigris. It breathes not fire, but a superheated cloud of acidic vapor that melts armor and flesh alike."
]
LEPROUS_BRASS_DRAKE.max_hp = 1500 # Manual Boost for "Tier 7" feel
LEPROUS_BRASS_DRAKE.current_hp = 1500
LEPROUS_BRASS_DRAKE.defensive_bonus = 80
LEPROUS_BRASS_DRAKE.development_points = 500 # XP

# --- TIER 5 HORRORS (Narrative Bosses) ---

# 1. MORGATH (Cosmic Horror)
MORGATH = create_template("Morgath, el Devorador de Soles", "Eldritch", "Heraldo", 15, 200, "Singularidad", 30, 8, 60)
MORGATH.titles = ["Heraldo del Eclipse Eterno"]
MORGATH.narrative_intro = "La luz de la habitación se atenúa hasta extinguirse. Un frío sepulcral te invade. De la oscuridad emerge una figura colosal, su boca es un abismo sin fin donde brillan, mortecinas, las luces de estrellas consumidas."
MORGATH.special_attack_desc = "Singularidad Gravitacional: Morgath abre su pecho revelando un vacío absoluto. Sientes cómo tu carne es estirada hacia él."

# 2. IK'THAL (Body Horror)
IKTHAL = create_template("Ik'Thal, el Arquitecto de Carne", "Amalgam", "Soberano", 15, 220, "Proyectil Vivo", 25, 4, 80)
IKTHAL.titles = ["Soberano de la Amalgama"]
IKTHAL.narrative_intro = "Escuchas un sonido húmedo, como miles de cuerpos chocando. Ante ti se alza una torre grotesca de extremidades humanas y rostros que gritan al unísono. Ik'Thal no tiene forma propia; él es todos los que ha consumido."
IKTHAL.special_attack_desc = "Reconstrucción Grotesca: Ik'Thal arranca extremidades de su propio cuerpo y las lanza como proyectiles vivos que intentan injertarse en tu piel."

# 3. LADY ASH (Spectral Horror)
LADY_ASH = create_template("La Dama del Velo de Ceniza", "Spirit", "Banshee", 15, 150, "Toque de Olvido", 35, 2, 90)
LADY_ASH.titles = ["Lágrima Final del Reino Caído"]
LADY_ASH.narrative_intro = "El suelo está cubierto de polvo gris. Una figura esbelta flota en silencio, vestida con harapos que alguna vez fueron seda real. No puedes ver su rostro, solo el velo que respira como si tuviera vida propia."
LADY_ASH.special_attack_desc = "Susurro del Olvido: La Dama levanta su velo y emite un sonido que borra tus recuerdos. Por un segundo, olvidas cómo luchar, cómo respirar."

# --- LEGACY BOSSES ---
# 1. THE CRIMSON WEAVER (Arachnid/Blood Horror)
CRIMSON_WEAVER = create_template("Crimson Weaver", "Monstrosity", "Hunter", 8, 85, "Serrated Mandibles", 14, 4, 35)
CRIMSON_WEAVER.titles = [
    "The Blood-Silk Architect",
    "A nightmarish arachnid that constructs webs from the extracted veins of its prey. It waits in the center of a pulsating red labyrinth."
]
CRIMSON_WEAVER.narrative_intro = "The air grows thick with the copper scent of blood. Sticky red threads cover the walls, pulsing rhythmically."

# 2. CORPSE AMALGAM (Undead/Body Horror)
CORPSE_AMALGAM = create_template("Corpse Amalgam", "Undead", "Berserker", 10, 120, "Crushing Limbs", 18, 5, 25)
CORPSE_AMALGAM.titles = [
    "The Screaming Legion",
    "A rolling mound of fused flesh, rotting limbs, and weeping faces. Every strike silences a voice, but another screams louder."
]
CORPSE_AMALGAM.narrative_intro = "A cacophony of screams echoes before you see it. A grotesque ball of limbs rolls into view."

# 3. VOID SENTINEL (Cosmic/Eldritch)
VOID_SENTINEL = create_template("Void Sentinel", "Construct", "Guardian", 12, 150, "Null-Blade", 22, 10, 50)
VOID_SENTINEL.titles = [
    "Warden of the Empty Dark",
    "Towering animate armor filled not with a body, but with the freezing vacuum of space. Looking into its visor invites madness."
]
VOID_SENTINEL.narrative_intro = "Heavy metallic footsteps shake the ground. The temperature drops to absolute zero nearby."

# 4. ROTTING COLOSSUS (Plague/Decay)
ROTTING_COLOSSUS = create_template("Rotting Colossus", "Giant", "Fighter", 11, 140, "Plague Censer", 16, 2, 60)
ROTTING_COLOSSUS.titles = [
    "Herald of Decay",
    "A hulking giant whose flesh bloats with pressurized rot. Toxic fumes leak from its pores, choking all life nearby."
]
ROTTING_COLOSSUS.narrative_intro = "Flies swarm in a dark cloud. A massive shape stumbles forward, dripping virulent sludge."

# 5. WHISPERING SHADE (Spectral/Psychological)
WHISPERING_SHADE = create_template("Whispering Shade", "Spirit", "Assassin", 9, 70, "Shadow Touch", 25, 1, 40)
WHISPERING_SHADE.titles = [
    "The Mirror of Ruin",
    "A flickering shadow that assumes the twisted visage of its observer. It whispers your past failures as it reaches for your throat."
]
WHISPERING_SHADE.narrative_intro = "Your shadow detaches itself from the floor and stands up, smiling with a mouth full of needles."

MONSTER_TEMPLATES = [
    GOBLIN_WARRIOR, WOLF, ORC_BERSERKER, DARK_CULTIST,
    CRIMSON_WEAVER, CORPSE_AMALGAM, VOID_SENTINEL, ROTTING_COLOSSUS, WHISPERING_SHADE,
    MORGATH, IKTHAL, LADY_ASH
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
