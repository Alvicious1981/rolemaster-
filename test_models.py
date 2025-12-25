from game.models import Character, Stats, Skill, Weapon, Armor, Rarity, GameState, WeatherState

def test_character_creation():
    print("Testing Character Creation...")
    # Create Stats
    stats = Stats(strength=90, agility=85)
    
    # Create Character
    hero = Character(
        name="Aragorn",
        race="Human",
        profession="Ranger",
        attributes=stats,
        max_hp=50,
        current_hp=50,
        armor_type=12,
        defensive_bonus=10
    )
    
    # Add Skills
    # Add Skills
    hero.skills["Longsword"] = Skill(name="Longsword", ranks=5, stat_bonus=10)
    
    print(f"Hero created: {hero.name} (HP: {hero.current_hp}/{hero.max_hp})")
    print(f"Strength: {hero.attributes.strength}")
    print(f"Skill 'Longsword' Bonus: {hero.skills['Longsword'].total_bonus}")
    
    assert hero.name == "Aragorn"
    assert hero.attributes.strength == 90
    assert hero.skills["Longsword"].total_bonus == 35 # 5*5 + 10
    print("Character Test Passed!\n")

def test_items():
    print("Testing Items...")
    sword = Weapon(
        name="Orc Cleaver",
        description="A crude but sharp blade.",
        rarity=Rarity.UNCOMMON,
        value=50,
        weight=2.5,
        damage=10,
        crit_range=90
    )
    print(f"Weapon: {sword.name}, Rarity: {sword.rarity.value}")
    assert sword.rarity == Rarity.UNCOMMON
    assert sword.damage == 10
    print("Item Test Passed!\n")

def test_gamestate():
    print("Testing GameState...")
    state = GameState(world_time_days=1, weather=WeatherState.RAIN)
    print(f"Time: Day {state.world_time_days}, Weather: {state.weather.value}")
    assert state.world_time_days == 1
    assert state.weather == WeatherState.RAIN
    print("GameState Test Passed!\n")

if __name__ == "__main__":
    test_character_creation()
    test_items()
    test_gamestate()
    print("All checks passed.")
