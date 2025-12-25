import os
from game.models import Character, GameState, Weapon, Rarity
from game.persistence import SaveManager

def test_persistence():
    print("Testing Persistence...")
    manager = SaveManager(save_dir="test_saves")
    
    # 1. Create complex objects
    player = Character(name="SaveTest", race="Elf", profession="Mage")
    player.attributes.intelligence = 99
    
    sword = Weapon(name="TestBlade", description="A test sword", rarity=Rarity.EPIC, value=100, weight=5, damage=20)
    player.equipped_weapon = sword
    player.inventory.append(sword)
    
    # NEW: Test Status Persistence
    from game.models import ActiveStatus
    poison = ActiveStatus(name="Poison", duration=5, magnitude=10, description="Nasty poison")
    player.status_effects.append(poison)
    
    gs = GameState()
    gs.world_time_days = 5
    
    # 2. Save
    manager.save_game(gs, player, "test_save.json")
    
    # 3. Load
    loaded_gs, loaded_player = manager.load_game("test_save.json")
    
    # 4. Assertions
    assert loaded_player is not None
    assert loaded_player.name == "SaveTest"
    assert loaded_player.attributes.intelligence == 99
    assert loaded_player.equipped_weapon.name == "TestBlade"
    assert loaded_player.equipped_weapon.rarity == Rarity.EPIC # Enum reconstruction check
    assert loaded_gs.world_time_days == 5
    
    # Status Check
    assert len(loaded_player.status_effects) == 1
    loaded_status = loaded_player.status_effects[0]
    assert loaded_status.name == "Poison"
    assert loaded_status.duration == 5
    assert loaded_status.magnitude == 10
    assert isinstance(loaded_status, ActiveStatus)
    
    print("Persistence Test Passed! \n(Loot, Enums, and ActiveStatus preserved)")

if __name__ == "__main__":
    test_persistence()
