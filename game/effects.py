from dataclasses import dataclass
from typing import Optional, List, Any
import random

# We'll need to import Character locally or depend on protocols to avoid circular imports
# For now, we assume duck typing for 'target' (Character) interactions.

@dataclass
class Effect:
    """Base class for all effects."""
    description: str

@dataclass
class DamageEffect(Effect):
    damage_type: str  # "Fire", "Cold", "Slash", etc.
    amount_dice: str  # e.g., "1d10", "2d6", "5" (fixed)
    bonus: int = 0
    
@dataclass
class HealEffect(Effect):
    amount_dice: str
    bonus: int = 0

@dataclass
class StatusEffect(Effect):
    status_name: str  # "Stunned", "Bleeding", "Sleep"
    duration_rounds: int
    magnitude: int = 0 # e.g. for Bleed amount or Stat penalty

def roll_dice_string(dice_str: str) -> int:
    """Parses 'XdY' or fixed int."""
    try:
        if 'd' in dice_str:
            num, sides = dice_str.split('d')
            num = int(num)
            sides = int(sides)
            total = 0
            for _ in range(num):
                total += random.randint(1, sides)
            return total
        else:
            return int(dice_str)
    except:
        return 0

def apply_effect(target: Any, effect: Effect) -> str:
    """Applies the effect to the target Character. Returns log message."""
    
    if isinstance(effect, DamageEffect):
        dmg = roll_dice_string(effect.amount_dice) + effect.bonus
        # Simple mitigation check could go here (e.g. resistance)
        target.current_hp -= dmg
        return f"Takes {dmg} {effect.damage_type} damage!"

    elif isinstance(effect, HealEffect):
        heal = roll_dice_string(effect.amount_dice) + effect.bonus
        old_hp = target.current_hp
        target.current_hp = min(target.max_hp, target.current_hp + heal)
        actual_heal = target.current_hp - old_hp
        return f"Heals for {actual_heal} HP."

    elif isinstance(effect, StatusEffect):
        from game.models import ActiveStatus
        # Format: "Name Duration" or "Name Magnitude/round"
        # We now use structured data
        
        status = ActiveStatus(
            name=effect.status_name,
            duration=effect.duration_rounds,
            magnitude=effect.magnitude,
            description=effect.description or effect.status_name
        )
            
        target.status_effects.append(status)
        return f"Is affected by {effect.status_name}!"

    return "Effect failed."
