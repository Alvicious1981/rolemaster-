from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional, Any
from enum import Enum, auto
from game.map_system import WorldMap

class Rarity(Enum):
    COMMON = "Common"
    UNCOMMON = "Uncommon"
    RARE = "Rare"
    EPIC = "Epic"
    LEGENDARY = "Legendary"

class EnemyTier(Enum):
    WEAK = "Weak"
    MEDIUM = "Medium"
    STRONG = "Strong"
    ELITE = "Elite"
    BOSS = "Boss"

@dataclass
class Affix:
    name: str
    description: str
    stat_modifiers: Dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Affix':
        return cls(**data)

@dataclass
class Item:
    name: str
    description: str
    rarity: Rarity
    value: int
    weight: float
    affixes: List[Affix] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data['rarity'] = self.rarity.value
        data['item_type'] = 'item'
        # Nested objects handled by asdict recursively? No, asdict converts nested dataclasses to dicts too.
        # But for reconstruction (from_dict) we need explicit control usually. 
        # asdict is good for saving if we convert Enum first.
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Item':
        data['rarity'] = Rarity(data['rarity'])
        affixes_data = data.pop('affixes', [])
        data['affixes'] = [Affix.from_dict(a) for a in affixes_data]
        
        # Polymorphism check handled by caller or simpler factory? 
        # Actually, let's keep it simple: Base Item doesn't strictly need to know subclasses unless we use a factory.
        # We'll rely on the subclass `from_dict` or a factory function.
        if 'item_type' in data:
            del data['item_type'] # Clean up before init
            
        return cls(**data)

@dataclass
class Weapon(Item):
    damage: int = 0
    attack_type: str = "Melee" 
    crit_range: int = 95
    
    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data['item_type'] = 'weapon'
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Weapon':
        # Re-use parent logic but instantiate Weapon
        data['rarity'] = Rarity(data['rarity'])
        affixes_data = data.pop('affixes', [])
        data['affixes'] = [Affix.from_dict(a) for a in affixes_data]
        if 'item_type' in data: del data['item_type']
        return cls(**data)

@dataclass
class Armor(Item):
    armor_type: int = 1 
    defensive_bonus: int = 0
    penalty: int = 0

    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data['item_type'] = 'armor'
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Armor':
        data['rarity'] = Rarity(data['rarity'])
        affixes_data = data.pop('affixes', [])
        data['affixes'] = [Affix.from_dict(a) for a in affixes_data]
        if 'item_type' in data: del data['item_type']
        return cls(**data)

@dataclass
class Consumable(Item):
    effect_type: str = "cure_status"  # cure_status, buff_immunity, hybrid_heal_cure
    target_status: str = ""           # bleeding, stunned, etc.
    duration: int = 0
    heal_amount: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data['item_type'] = 'consumable'
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Consumable':
        data['rarity'] = Rarity(data['rarity'])
        affixes_data = data.pop('affixes', [])
        data['affixes'] = [Affix.from_dict(a) for a in affixes_data]
        if 'item_type' in data: del data['item_type']
        return cls(**data)

# Factory for items
def item_factory(data: Dict[str, Any]) -> Item:
    itype = data.get('item_type', 'item')
    if itype == 'weapon':
        return Weapon.from_dict(data)
    elif itype == 'armor':
        return Armor.from_dict(data)
    elif itype == 'consumable':
        return Consumable.from_dict(data)
    else:
        return Item.from_dict(data)

@dataclass
class Stats:
    strength: int = 50
    agility: int = 50
    constitution: int = 50
    intelligence: int = 50
    intuition: int = 50
    presence: int = 50
    appearance: int = 50
    quickness: int = 50
    reasoning: int = 50
    empathy: int = 50
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Stats':
        return cls(**data)

@dataclass
class Skill:
    name: str
    ranks: int = 0
    stat_bonus: int = 0
    item_bonus: int = 0
    special_bonus: int = 0
    
    @property
    def total_bonus(self) -> int:
        return (self.ranks * 5) + self.stat_bonus + self.item_bonus + self.special_bonus
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Skill':
        return cls(**data)

@dataclass
class ActiveStatus:
    name: str # e.g. "Bleeding", "Stunned"
    duration: int # rounds
    magnitude: int = 0
    description: str = ""
    effect_type: str = "debuff" # debuff/buff
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
        
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ActiveStatus':
        return cls(**data)

@dataclass
class Character:
    name: str
    race: str
    profession: str
    level: int = 1
    current_xp: int = 0
    next_level_xp: int = 1000
    current_hp: int = 10
    max_hp: int = 10
    current_pp: int = 0
    max_pp: int = 0
    gold: int = 0
    
    attributes: Stats = field(default_factory=Stats)
    skills: Dict[str, Skill] = field(default_factory=dict)
    
    # Inventory
    inventory: List[Item] = field(default_factory=list)
    equipped_weapon: Optional[Weapon] = None
    equipped_armor: Optional[Armor] = None
    
    # Combat Stats (Derived/Current)
    defensive_bonus: int = 0
    armor_type: int = 1 # Light/None
    
    development_points: int = 0
    # Status & Resources
    status_effects: List[ActiveStatus] = field(default_factory=list)
    fate_points: int = 3
    secondary_class: Optional[str] = None # Ascension
    
    # Factions: Name -> Reputation Value (-100 to 100)
    factions: Dict[str, int] = field(default_factory=lambda: {"Kingdom": 0, "Adventurers Guild": 0, "The Circle": 0})
    
    # Talents
    talents: List[str] = field(default_factory=list) # List of Talent IDs

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "race": self.race,
            "profession": self.profession,
            "level": self.level,
            "tier": self.tier.value,
            "attributes": self.attributes.to_dict(),
            "max_hp": self.max_hp,
            "current_hp": self.current_hp,
            "max_pp": self.max_pp,
            "current_pp": self.current_pp,
            "armor_type": self.armor_type,
            "defensive_bonus": self.defensive_bonus,
            "skills": {k: v.to_dict() for k, v in self.skills.items()},
            "titles": self.titles,
            "learned_spell_lists": self.learned_spell_lists,
            "current_xp": self.current_xp,
            "next_level_xp": self.next_level_xp,
            "development_points": self.development_points,
            "status_effects": [s.to_dict() for s in self.status_effects],
            "fate_points": self.fate_points,
            "gold": self.gold,
            "inventory": [i.to_dict() for i in self.inventory],
            "equipped_weapon": self.equipped_weapon.to_dict() if self.equipped_weapon else None,
            "equipped_armor": self.equipped_armor.to_dict() if self.equipped_armor else None,
            "secondary_class": self.secondary_class,
            "factions": self.factions,
            "talents": self.talents
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Character':
        # Reconstruct complex objects
        data['attributes'] = Stats.from_dict(data['attributes'])
        data['skills'] = {k: Skill.from_dict(v) for k, v in data['skills'].items()}
        data['inventory'] = [item_factory(i) for i in data['inventory']]
        
        # The original had tier handling here, but the instruction removes it.
        # if 'tier' in data:
        #     data['tier'] = EnemyTier(data['tier'])
        # else:
        #      data['tier'] = EnemyTier.WEAK # Default for old saves
        
        # Handle Status Effects safely (backward compat if old saves exist with strings?)
        # For now, strict: assume list of dicts or list of ActiveStatus
        data['status_effects'] = status_objs
        
        if data.get('equipped_weapon'):
            data['equipped_weapon'] = item_factory(data['equipped_weapon'])
        if data.get('equipped_armor'):
            data['equipped_armor'] = item_factory(data['equipped_armor'])
            
        return cls(**data)

@dataclass
class Quest:
    title: str
    description: str
    is_completed: bool = False
    rewards: Dict[str, Any] = field(default_factory=dict)
    
    # Objective Tracking
    target_enemy: Optional[str] = None # e.g. "Goblin"
    target_count: int = 0
    current_count: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
        
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Quest':
        return cls(**data)

@dataclass
class EnemyEntry:
    name: str
    encounters: int = 0
    kills: int = 0
    killed_by: int = 0
    is_nemesis: bool = False
    nemesis_level: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
        
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'EnemyEntry':
        return cls(**data)

class WeatherState(Enum):
    CLEAR = "Clear"
    CLOUDY = "Cloudy"
    RAIN = "Rain"
    STORM = "Storm"
    FOG = "Fog"

@dataclass
class GameState:
    world_time_days: int = 0
    world_time_hours: int = 0
    weather: WeatherState = WeatherState.CLEAR
    
    quest_log: List[Quest] = field(default_factory=list)
    bestiary: Dict[str, EnemyEntry] = field(default_factory=dict)
    reputation: Dict[str, int] = field(default_factory=dict)
    
    # Map
    world_map: Optional[WorldMap] = None
    player_x: int = 0
    player_y: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "world_time_days": self.world_time_days,
            "world_time_hours": self.world_time_hours,
            "weather": self.weather.value,
            "quest_log": [q.to_dict() for q in self.quest_log],
            "bestiary": {k: v.to_dict() for k, v in self.bestiary.items()},
            "reputation": self.reputation,
            "world_map": self.world_map.to_dict() if self.world_map else None,
            "player_x": self.player_x,
            "player_y": self.player_y
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'GameState':
        data['weather'] = WeatherState(data['weather'])
        data['quest_log'] = [Quest.from_dict(q) for q in data['quest_log']]
        data['bestiary'] = {k: EnemyEntry.from_dict(v) for k, v in data['bestiary'].items()}
        
        if data.get('world_map'):
             data['world_map'] = WorldMap.from_dict(data['world_map'])
        else:
             data['world_map'] = None
             
        # Default coords if missing
        data.setdefault('player_x', 0)
        data.setdefault('player_y', 0)
        
        # Default Gold
        if 'gold' not in data: data['gold'] = 100
        
        return cls(**data)
