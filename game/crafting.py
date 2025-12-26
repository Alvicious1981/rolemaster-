from dataclasses import dataclass, field
from typing import List, Dict
from game.models import Item, Rarity

@dataclass
class Recipe:
    name: str
    description: str
    inputs: Dict[str, int] # e.g. {"Iron Ore": 2, "Wood": 1}
    output_item: Item
    level_req: int = 1
    cost_gold: int = 10

# Helper to create result items
def _create_sword():
    from game.models import Weapon, Rarity
    return Weapon(name="Iron Sword", description="Hand-forged.", rarity=Rarity.COMMON, value=20, weight=5.0, damage=12)

def _create_plate():
    from game.models import Armor, Rarity
    return Armor(name="Iron Plate", description="Sturdy.", rarity=Rarity.UNCOMMON, value=50, weight=20.0, defensive_bonus=10, armor_type=18)

def _create_potion():
    # Potions might be Items with "consume" logic? 
    # For now just an item, usage logic handles name check
    return Item(name="Health Potion", description="Heals 20 HP.", rarity=Rarity.COMMON, value=15, weight=0.5)

# RECIPE DATABASE
# We use functions or pre-defined items? 
# To avoid circular imports, we might define them dynamically or use simple factories.
RECIPES = [
    Recipe("Forge Iron Sword", "Standard blade.", {"Iron Ore": 3, "Leather": 1}, _create_sword(), level_req=1, cost_gold=20),
    Recipe("Forge Iron Plate", "Heavy protection.", {"Iron Ore": 5}, _create_plate(), level_req=2, cost_gold=50),
    Recipe("Brew Health Potion", "Restorative brew.", {"Red Herb": 2, "Water Vial": 1}, _create_potion(), level_req=1, cost_gold=5),
]

def get_player_material_count(inventory: List[Item], mat_name: str) -> int:
    return sum(1 for i in inventory if i.name == mat_name)

def can_craft(inventory: List[Item], recipe: Recipe, gold: int) -> bool:
    if gold < recipe.cost_gold: return False
    for mat, count in recipe.inputs.items():
        if get_player_material_count(inventory, mat) < count:
            return False
    return True

def craft_item(inventory: List[Item], recipe: Recipe) -> str:
    # Consume materials
    # This is tricky because we need to remove N instances
    for mat, count in recipe.inputs.items():
        removed = 0
        # Iterate copy or use index logic
        # Simple approach: find and remove one by one
        for _ in range(count):
            for i in inventory:
                if i.name == mat:
                    inventory.remove(i)
                    break
    
    # Add Output
    # We need a fresh instance! 
    # If recipe.output_item is a single instance, we are giving references.
    # Recipe should probably store a Factory or we copy.
    # For now, let's assume simple copy via data reconstruction if needed, or just append distinct object?
    # Python objects are references. If `_create_sword()` returns a NEW object each time it is called in the list...
    # Wait, the list is defined once. So `output_item` IS a single instance.
    # WE MUST CLONE IT.
    import copy
    new_item = copy.deepcopy(recipe.output_item)
    inventory.append(new_item)
    
    return f"Crafted {new_item.name}!"
