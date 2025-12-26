from dataclasses import dataclass, field
from typing import List, Dict, Callable, Any
from game.effects import Effect, DamageEffect, HealEffect, StatusEffect

@dataclass
class Spell:
    name: str
    level: int
    cost_pp: int
    range_desc: str # e.g. "100'", "Touch"
    duration_desc: str # e.g. "Instant", "1 min/lvl"
    description: str
    target_type: str = "Single" # Single, Area, Self
    effects: List[Effect] = field(default_factory=list)

@dataclass
class SpellList:
    name: str
    spells: Dict[int, Spell] = field(default_factory=dict)
    
    def get_spell(self, level: int) -> Spell:
        return self.spells.get(level)

# ==========================================
# SPELL DATA
# ==========================================

# 1. Fire Law (Magician)
FIRE_LAW = SpellList(name="Fire Law")
FIRE_LAW.spells = {
    1: Spell("Boil Water", 1, 1, "Touch", "Instant", "Boils 1 pint of water.", 
             effects=[DamageEffect(description="Scalds target", damage_type="Heat", amount_dice="1")]),
    2: Spell("Warm Solid", 2, 2, "Touch", "24 hours", "Warms 1 cu' of stone/metal."),
    3: Spell("Fire Bolt I", 3, 3, "100'", "Instant", "Shoots a bolt of fire. Attack Roll.",
             effects=[DamageEffect(description="Burns target", damage_type="Fire", amount_dice="1d10", bonus=5)]),
    4: Spell("Heat Solid", 4, 4, "Touch", "1 min/lvl", "Heats object to burning point.",
             effects=[DamageEffect(description="Burns on contact", damage_type="Fire", amount_dice="1d6")]),
    5: Spell("Fire Ball I", 5, 5, "100'", "Instant", "20' radius explosion. Fire ball attack.", 
             target_type="Area",
             effects=[DamageEffect(description="Explosion", damage_type="Fire", amount_dice="2d10")]),
    10: Spell("Fire Bolt III", 10, 10, "300'", "Instant", "Tripled damage fire bolt.",
             effects=[DamageEffect(description="Incinerates target", damage_type="Fire", amount_dice="3d10", bonus=15)])
}

# 2. Nature's Way (Ranger/Animist)
NATURE_WAY = SpellList(name="Nature's Way")
NATURE_WAY.spells = {
    1: Spell("Predict Weather", 1, 1, "Self", "Instant", "Know weather for 24 hours."),
    3: Spell("Nature's Path", 3, 3, "Self", "10 min/lvl", "Move silent/unseen in nature +20.",
             effects=[StatusEffect(description="Grants stealth", status_name="Stealth", duration_rounds=10, magnitude=20)]),
    5: Spell("Animal Bond", 5, 5, "10'", "P", "Befriend normal animal.",
             effects=[StatusEffect(description="Animal is friendly", status_name="Charmed", duration_rounds=60)]),
    10: Spell("Call Storm", 10, 15, "1 mile", "1 hour", "Summons a thunderstorm.")
}

# 3. Spirit Mastery (Cleric)
SPIRIT_MASTERY = SpellList(name="Spirit Mastery")
SPIRIT_MASTERY.spells = {
    1: Spell("Sleep V", 1, 1, "50'", "1 min/lvl", "Puts target (lvl 1-5) to sleep.",
             effects=[StatusEffect(description="Target falls asleep", status_name="Sleep", duration_rounds=5)]),
    3: Spell("Charm Kind", 3, 3, "10'", "1 hour/lvl", "Charms humanoid target.",
             effects=[StatusEffect(description="Target is friendly", status_name="Charmed", duration_rounds=60)]),
    5: Spell("Hold Person", 5, 5, "50'", "Concentration", "Paralyzes target.",
             effects=[StatusEffect(description="Target cannot move", status_name="Paralyzed", duration_rounds=5)]),
    # Utility Heal
    2: Spell("Minor Healing", 2, 2, "Touch", "Instant", "Heals 1d10 HP.",
             effects=[HealEffect(description="Restores health", amount_dice="1d10")])
}

# 4. Ice Law (Magician)
ICE_LAW = SpellList(name="Ice Law")
ICE_LAW.spells = {
    1: Spell("Freeze Water", 1, 1, "Touch", "Instant", "Freezes 1 cu' of water.",
             effects=[DamageEffect(description="Cold Snap", damage_type="Cold", amount_dice="1d4")]),
    2: Spell("Numbness", 2, 2, "20'", "1 round/lvl", "Target suffers -10 OB due to cold.",
             effects=[StatusEffect(description="Numbed by cold", status_name="Slowed", duration_rounds=5, magnitude=10)]),
    3: Spell("Ice Bolt I", 3, 3, "100'", "Instant", "Shoots a shard of ice. Attack Roll.",
             effects=[DamageEffect(description="Pierces with ice", damage_type="Cold", amount_dice="1d10", bonus=5)]),
    5: Spell("Frost Ball", 5, 5, "100'", "Instant", "20' radius frost explosion.", 
             target_type="Area",
             effects=[DamageEffect(description="Freezing explosion", damage_type="Cold", amount_dice="2d10"),
                      StatusEffect(description="Frozen solid", status_name="Stunned", duration_rounds=1)]),
    10: Spell("Blizzard", 10, 20, "1 mile", "1 hour", "Summons a blizzard.")
}

# 5. Protection (Utility)
PROTECTION = SpellList(name="Protection")
PROTECTION.spells = {
    1: Spell("Blur", 1, 1, "Self", "1 min/lvl", "Adds +10 DB.",
             effects=[StatusEffect(description="Hard to hit", status_name="Blessed", duration_rounds=10, magnitude=10)]),
    3: Spell("Shield", 3, 3, "Self", "1 min/lvl", "Invisible shield +25 DB.",
             effects=[StatusEffect(description="Ranged Shield", status_name="Shielded", duration_rounds=10, magnitude=25)]),
    5: Spell("Iron Skin", 5, 5, "Self", "10 min/lvl", "Skin becomes iron (AT 20).",
              effects=[StatusEffect(description="Iron Skin", status_name="Armored", duration_rounds=60, magnitude=20)]) # Logic needs to handle Armor Type change later
}

ALL_SPELL_LISTS = {
    "Fire Law": FIRE_LAW,
    "Nature's Way": NATURE_WAY,
    "Spirit Mastery": SPIRIT_MASTERY,
    "Protection": PROTECTION
}

# 6. Lightning Law (Magician)
LIGHTNING_LAW = SpellList(name="Lightning Law")
LIGHTNING_LAW.spells = {
    1: Spell("Shock", 1, 1, "Touch", "Instant", "Jolt of electricity.",
             effects=[DamageEffect(description="Zaps target", damage_type="Lightning", amount_dice="1d6")]),
    3: Spell("Lightning Bolt I", 3, 3, "100'", "Instant", "Bolt of lightning. High Crit.",
             effects=[DamageEffect(description="Electrutes target", damage_type="Lightning", amount_dice="1d10", bonus=10)]),
    5: Spell("Thunder Clap", 5, 5, "Self", "Instant", "Stuns enemies in 10'.",
             target_type="Area",
             effects=[StatusEffect(description="Deafening noise", status_name="Stunned", duration_rounds=2)]),
    10: Spell("Chain Lightning", 10, 15, "100'", "Instant", "Arcs to multiple targets.",
             target_type="Area",
             effects=[DamageEffect(description="Chain Arcs", damage_type="Lightning", amount_dice="2d10", bonus=20)])
}
ALL_SPELL_LISTS["Lightning Law"] = LIGHTNING_LAW

# Update Spirit Mastery with Greater Heal
SPIRIT_MASTERY.spells[5] = Spell("Greater Healing", 5, 8, "Touch", "Instant", "Heals 3d10 HP.",
             effects=[HealEffect(description="Major restoration", amount_dice="3d10")]) # Replaces Hold Person lvl 5 or just add?
# Dictionary key collision, let's move Hold Person to 6 or just overwrite for now as slots are 1-10.
# Actually, let's keep Hold Person at 5 and put Greater Heal at 6 (if system supports it) or replace.
# User asked for Greater Heal specifically. I'll put it at Lvl 6.
SPIRIT_MASTERY.spells[6] = Spell("Greater Healing", 6, 8, "Touch", "Instant", "Heals 3d10 HP.",
             effects=[HealEffect(description="Major restoration", amount_dice="3d10")])
