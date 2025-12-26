from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class CombatEvent:
    attacker_name: str
    target_name: str
    action_type: str # "Attack", "Spell", "item"
    weapon_name: str
    
    # Mechanics
    roll_total: int
    damage: int
    is_crit: bool
    crit_severity: Optional[str] = None
    is_fatal: bool = False
    
    # Flavor
    flavor_tags: List[str] = field(default_factory=list) # "Fire", "Slash", "Miss", "Dodge"
    
    def summary(self) -> str:
        return f"{self.attacker_name} {self.action_type}s {self.target_name} with {self.weapon_name} for {self.damage} dmg."
