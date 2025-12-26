import random
import statistics

# ==========================================
# 1. SIMULATION ENGINE (Simplified Models)
# ==========================================

def roll_d100():
    return random.randint(1, 100)

def roll_open_ended():
    total = 0
    while True:
        roll = roll_d100()
        total += roll
        if roll <= 95: # Standard non-open range
            break
        # If 96-100, roll again
    return total

class Fighter:
    def __init__(self):
        self.level = 1
        self.xp = 0
        self.max_hp = 100
        self.current_hp = 100
        self.ob = 50 # Offensive Bonus
        self.db = 20 # Defensive Bonus
        self.damage_die = 15 # sword
        self.potions = 1
        self.fights_survived = 0

    def heal(self):
        # Mechanic: Heal 50% max HP
        amount = int(self.max_hp * 0.5)
        self.current_hp = min(self.max_hp, self.current_hp + amount)
        self.potions -= 1

    def level_up(self):
        self.level += 1
        self.max_hp += 20
        self.current_hp = self.max_hp # Full heal on level up simulation choice
        self.ob += 5
        self.db += 2
        self.xp = 0

class Monster:
    def __init__(self, tier):
        self.tier = tier
        # Scaling based on provided formulas roughly
        self.max_hp = 40 * tier 
        self.current_hp = self.max_hp
        self.ob = 30 + (tier * 10)
        self.db = 10 + (tier * 5)
        self.damage = 10 + (tier * 5)

def resolve_combat(player, enemy):
    rounds = 0
    while player.current_hp > 0 and enemy.current_hp > 0:
        rounds += 1
        if rounds > 100: break # Stalemate breaker
        
        # Player Attack
        net_roll = roll_open_ended() + player.ob - enemy.db
        if net_roll > 90: # Hit threshold simplified
            dmg = player.damage_die + (net_roll - 90) // 2 # Excess roll adds damage
            enemy.current_hp -= max(0, dmg)
            
        if enemy.current_hp <= 0: break
        
        # Enemy Attack
        net_roll = roll_open_ended() + enemy.ob - player.db
        if net_roll > 90:
            dmg = enemy.damage + (net_roll - 90) // 2
            player.current_hp -= max(0, dmg)
            
    return player.current_hp > 0

# ==========================================
# 2. RUNNER
# ==========================================

SIMULATION_COUNT = 500
results = []
max_levels = []
long_runs = 0

print(f"Running {SIMULATION_COUNT} Simulations...")

for i in range(SIMULATION_COUNT):
    p = Fighter()
    game_over = False
    
    while not game_over:
        # 1. Spawn Enemy based on Level (Scaling Challenge)
        tier = min(5, (p.level + 1) // 2)
        enemy = Monster(tier)
        
        # 2. Fight
        won = resolve_combat(p, enemy)
        
        if won:
            p.fights_survived += 1
            p.xp += 100
            
            # 3. Loot (Potion Chance)
            if random.random() < 0.30:
                p.potions += 1
                
            # 4. Heal Logic (Smart Bot)
            if p.current_hp < (p.max_hp * 0.4) and p.potions > 0:
                p.heal()
                
            # 5. Level Up
            if p.xp >= (p.level * 200): # Simple linear curve
                p.level_up()
        else:
            game_over = True
            
    results.append(p.fights_survived)
    max_levels.append(p.level)
    if p.fights_survived > 20:
        long_runs += 1

# ==========================================
# 3. ANALYSIS
# ==========================================

avg_survived = statistics.mean(results)
max_survived = max(results)
avg_level = statistics.mean(max_levels)

print("\n=== HALL OF HEROES STATISTICS ===")
print(f"Total Simulations: {SIMULATION_COUNT}")
print(f"Average Fights Survived: {avg_survived:.1f}")
print(f"Best Run: {max_survived} fights")
print(f"Average Level Reached: {avg_level:.1f}")
print(f"Runs > 20 Rounds: {long_runs} ({long_runs/SIMULATION_COUNT*100:.1f}%)")
print("=================================")
