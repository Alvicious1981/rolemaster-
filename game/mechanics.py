import random
from typing import Dict, Any, Tuple
from game.models import Character, Stats, Weapon, Armor, GameState, WeatherState, Rarity

from game.config import OPEN_ENDED_HIGH, OPEN_ENDED_LOW
from game.data import CRITICAL_TABLE

# ==========================================
# 1. DICE SYSTEM
# ==========================================

def roll_d100() -> int:
    """Standard 1-100 roll."""
    return random.randint(1, 100)

def roll_d100_open_ended(high_only: bool = False) -> int:
    """
    Rolls d100 with open-ended rules.
    If 96-100: Roll again and add.
    If 01-05 (and not high_only): Roll again and subtract (the subtraction roll is high-open-ended).
    """
    roll = roll_d100()
    
    if roll >= OPEN_ENDED_HIGH:
        # High Open-Ended
        next_roll = roll_d100_open_ended(high_only=True)
        return roll + next_roll
    
    if not high_only and roll <= OPEN_ENDED_LOW:
        # Low Open-Ended
        # The prompt says: "If 01-05, roll again and SUBTRACT. Repeat if 96-100 (on the second roll)."
        # This implies the second roll is treated as a High Open-Ended roll subtracted from the first.
        next_roll = roll_d100_open_ended(high_only=True)
        return roll - next_roll
        
    return roll

def lookup_attack_table(roll: int, armor_type: int) -> Tuple[int, str]:
    """
    Simulates a lookup in an Attack Table.
    Returns (damage, critical_severity).
    critical_severity is None, or 'A' through 'E'.
    
    Logic:
    - Higher Armor Type (1-20) reduces effective roll.
    - Roll must exceed threshold to deal damage.
    """
    # AT 1 (Skin) to 20 (Plate).
    # Heavier armor reduces damage by shifting the column (simulated by reducing roll).
    # However, heavier armor often makes you EASIER to hit but harder to damage.
    # For this simulation, we'll keep it simple: Armor reduces incoming damage potential directly.
    
    # Simulation: Effective Roll = Roll - (AT * 3).
    # If using RM logic, higher AT is plate.
    effective_roll = roll - (armor_type * 3)
    
    damage = 0
    crit = None
    
    if effective_roll <= 50:
        damage = 0
    else:
        # Linear damage scaling
        damage = int((effective_roll - 50) / 2)
    
    # Critical Determination
    # If damage is high, or roll was very high
    if effective_roll >= 100:
        crit = "A"
    if effective_roll >= 120:
        crit = "B"
    if effective_roll >= 140:
        crit = "C"
    if effective_roll >= 160:
        crit = "D"
    if effective_roll >= 180:
        crit = "E"
        
    return damage, crit

# ==========================================
# 3. COMBAT RESOLUTION
# ==========================================

def resolve_attack(attacker: Character, defender: Character, weapon: Weapon, gamestate: GameState) -> Dict[str, Any]:
    """
    Calculates the outcome of a single attack.
    """
    # 1. OB Calculation
    # For now, assuming weapon skill maps to weapon name or a generic 'Melee' skill
    # Simple lookup logic: try to find skill matching weapon name, else default 0
    skill_bonus = attacker.skills.get(weapon.name).total_bonus if attacker.skills.get(weapon.name) else 0
    if not skill_bonus and weapon.name == "Fist": # Default melee
        skill_bonus = attacker.attributes.strength / 2 # Simple default
        
    ob = skill_bonus + attacker.attributes.strength # Stat bonus simplified
    
    # 2. DB Calculation
    db = defender.defensive_bonus + (defender.attributes.quickness - 50) # Agility/Quickness bonus
    
    # 3. Weather Modifiers
    weather_mod = 0
    if weapon.attack_type == "Ranged":
        if gamestate.weather in [WeatherState.RAIN, WeatherState.STORM]:
            weather_mod = -20
        elif gamestate.weather == WeatherState.FOG:
            weather_mod = -40
            
    # 4. The Roll
    raw_roll = roll_d100_open_ended()
    net_roll = raw_roll + ob - db + weather_mod
    
    # 5. Lookup Result
    damage, crit_severity = lookup_attack_table(net_roll, defender.armor_type)
    
    # 6. Critical Text
    crit_text = ""
    is_fatal = False
    status_effect = ""
    flavor_type = "Normal" # Default flavor
    
    if crit_severity:
        d_type = "Slash" # Default
        if "Mace" in weapon.name or "Hammer" in weapon.name: d_type = "Crush"
        elif "Bow" in weapon.name or "Dagger" in weapon.name: d_type = "Pierce"
        
        crit_entry = CRITICAL_TABLE.get(d_type, CRITICAL_TABLE["Slash"]).get(crit_severity, "")
        crit_text = f"CRITICAL {crit_severity}: {crit_entry}"
        flavor_type = "Critical"
        
        if "Instant Death" in crit_entry or "Dying" in crit_entry:
            is_fatal = True
        
        if "Bleeding" in crit_entry:
            status_effect = "Bleeding"
        if "Stunned" in crit_entry:
            status_effect = "Stunned"

    # Apply damage to defender
    defender.current_hp -= damage
    if defender.current_hp <= 0:
        defender.current_hp = 0
        is_fatal = True
        
    return {
        "raw_roll": raw_roll,
        "net_roll": net_roll,
        "damage": damage,
        "crit_severity": crit_severity,
        "critical_text": crit_text,
        "is_fatal": is_fatal,
        "status_effect": status_effect,
        "flavor": flavor_type
    }

# ==========================================
# 4. CHARACTER GENERATION
# ==========================================

def generate_attributes() -> Stats:
    """Generates a Stats object with 10 random d100 rolls."""
    # Using open-ended? User said "Logic for rolling stats (10d100)".
    # Usually stats are capped 1-100 or 1-100+ but rare.
    # Safe bet: standard d100 to avoid level 1 chars with 300 Str.
    vals = [roll_d100() for _ in range(10)]
    
    # Map these to the stats fields sequentially
    return Stats(
        strength=vals[0],
        agility=vals[1],
        constitution=vals[2],
        intelligence=vals[3],
        intuition=vals[4],
        presence=vals[5],
        appearance=vals[6],
        quickness=vals[7],
        reasoning=vals[8],
        empathy=vals[9]
    )

def calculate_max_hp(constitution: int, ranks: int) -> int:
    """
    Calculates HP based on Con and Body Development ranks.
    Simple formula: Con/10 + Ranks * D10.
    """
    base = constitution // 10
    hp_from_ranks = ranks * 10
    # Or strict rolemaster: each rank gives a die roll. We'll use average for stability or max.
    # Let's use fixed value per rank for simplicity in this function, or imply the user rolled.
    return base + hp_from_ranks

# ==========================================
# 5. TIME & WEATHER
# ==========================================

def advance_time(gamestate: GameState, hours: int):
    """Advances world time."""
    gamestate.world_time_hours += hours
    while gamestate.world_time_hours >= 24:
        gamestate.world_time_hours -= 24
        gamestate.world_time_days += 1
    
    # Trigger weather change check on long durations?
    if hours >= 1:
        update_weather(gamestate)

def update_weather(gamestate: GameState):
    """Randomly changes weather."""
    roll = roll_d100()
    # Simple probability table
    if roll <= 40:
        gamestate.weather = WeatherState.CLEAR
    elif roll <= 70:
        gamestate.weather = WeatherState.CLOUDY
    elif roll <= 85:
        gamestate.weather = WeatherState.RAIN
    elif roll <= 95:
        gamestate.weather = WeatherState.FOG
    else:
        gamestate.weather = WeatherState.STORM

# ==========================================
# 6. PROGRESSION & MAGIC
# ==========================================

def award_xp(player: Character, amount: int) -> bool:
    """
    Adds XP and checks for level up.
    Returns True if leveled up.
    """
    player.current_xp += amount
    if player.current_xp >= player.next_level_xp:
        # Level Up!
        player.level += 1
        player.development_points += 10 # 10 DP per level
        player.next_level_xp = int(player.next_level_xp * 1.5) # Scaling curve
        
        # Max PP Increase (Simple rule +1 per level per realm, assume 1 realm)
        # Or based on stat.
        player.max_pp += 1 + (player.attributes.intelligence // 20)
        player.current_pp = player.max_pp
        
        # Heal on level up?
        player.current_hp = player.max_hp 
        
        return True
    return False

def spend_dp(player: Character, choice_type: str, target_name: str) -> str:
    """
    Spends DP to improve character.
    choice_type: 'stat' or 'skill'
    target_name: 'strength' or 'Longsword'
    """
    if player.development_points <= 0:
        return "Not enough Development Points."
        
    COST = 1 # Simple 1 DP cost
    
    if choice_type == 'stat':
        # Improve Stat
        # In RM, you roll for stat gain. Here we'll just add d10 for gratification.
        if hasattr(player.attributes, target_name):
            val = getattr(player.attributes, target_name)
            if val >= 100: return "Stat already maxed."
            
            gain = random.randint(1, 10)
            new_val = min(100, val + gain)
            setattr(player.attributes, target_name, new_val)
            player.development_points -= COST
            return f"Increased {target_name} by {gain} to {new_val}."
        else:
            return "Invalid stat."
            
    elif choice_type == 'skill':
        # Improve Skill
        # If skill doesn't exist, create it
        from game.models import Skill
        if target_name not in player.skills:
            player.skills[target_name] = Skill(name=target_name, ranks=0)
            
        skill = player.skills[target_name]
        skill.ranks += 1
        player.development_points -= COST
        return f"Increased {target_name} ranks to {skill.ranks}."
        
    return "Invalid choice."

from game.spells import ALL_SPELL_LISTS, Spell
from game.effects import apply_effect

def cast_spell(caster: Character, target: Character, spell_list_name: str, spell_level: int) -> Dict[str, Any]:
    """
    Attempts to cast a spell.
    """
    s_list = ALL_SPELL_LISTS.get(spell_list_name)
    if not s_list:
        return {"success": False, "message": "Unknown Spell List."}
        
    spell = s_list.get_spell(spell_level)
    if not spell:
        return {"success": False, "message": "Unknown Spell level."}
        
    # Check PP
    if caster.current_pp < spell.cost_pp:
        return {"success": False, "message": "Not enough Power Points."}
        
    # Spend PP
    caster.current_pp -= spell.cost_pp
    
    # Casting Roll (Base Spell Casting)
    # Simple System: Base Failure chance 5%.
    roll = roll_d100_open_ended()
    
    # Check Fumble
    if roll <= 5:
        return {"success": False, "message": f"Spell Failure! Roll {roll}. The energy fizzles dangerously."}
    
    # Apply Effects
    log_messages = [f"Casted {spell.name}!"]
    damage_total = 0
    
    if not spell.effects:
       log_messages.append(spell.description)
    
    for effect in spell.effects:
        result_msg = apply_effect(target if target else caster, effect)
        log_messages.append(result_msg)
        
        # Track damage for UI reporting if needed
        # (Naive parsing or we could return structure from apply_effect)
        if "damage" in result_msg:
             try:
                 # "Takes X Fire damage"
                 damage_total += int(result_msg.split(' ')[1])
             except:
                 pass
    
    full_msg = " ".join(log_messages)

    return {
        "success": True, 
        "message": full_msg, 
        "spell": spell,
        "damage": damage_total
    }

# ==========================================
# 7. TURN MAINTENANCE
# ==========================================

def process_end_of_turn(gamestate: GameState, player: Character) -> List[str]:
    """
    Processes DoT and status durations.
    Returns log messages.
    """
    messages = []
    
    # Process structured list
    active_statuses = []
    
    for status in player.status_effects:
        # Check type (just in case of mixed legacy data, though we shouldn't have mixed anymore)
        if not hasattr(status, 'duration'):
            continue
            
        keep = True
        
        # 1. Effects Logic
        if status.name == "Bleeding":
            dmg = status.magnitude
            player.current_hp -= dmg
            messages.append(f"You bleed for {dmg} damage.")
            
        elif status.name == "Stunned":
             messages.append("You are stunned!")
             
        # 2. Duration Logic
        if status.duration > 0: # 0 could mean permanent? For now assume finite.
            status.duration -= 1
            if status.duration <= 0:
                messages.append(f"{status.name} wears off.")
                keep = False
        
        if keep:
            active_statuses.append(status)
            
    player.status_effects = active_statuses
    
    # Check Death by DoT
    if player.current_hp <= 0:
        messages.append("You have succumbed to your wounds...")
        
    return messages

def equip_item(player: Character, item: Item) -> str:
    """
    Equips an item to the correct slot.
    Returns success message.
    """
    if "Weapon" in str(type(item)): # Simple type check or isinstance(item, Weapon)
        # unequip current if any
        if player.equipped_weapon:
            player.inventory.append(player.equipped_weapon)
        
        # equip new
        player.equipped_weapon = item
        if item in player.inventory:
            player.inventory.remove(item)
            
        return f"Equipped weapon: {item.name}"
        
    elif "Armor" in str(type(item)):
        if player.equipped_armor:
            player.inventory.append(player.equipped_armor)
            
        player.equipped_armor = item
        player.armor_type = item.armor_type
        player.defensive_bonus = item.defensive_bonus
        
        if item in player.inventory:
            player.inventory.remove(item)
            
        return f"Equipped armor: {item.name}"
        
    return "Cannot equip this item."

