
import sys
import os

# Add parent directory to path to import game modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game.bestiary import MONSTER_TEMPLATES
from game.loot import CONSUMABLES_DATA, LEGENDARY_ARSENAL, ADJECTIVES

def main():
    # Get absolute path to the root directory
    root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_file = os.path.join(root_dir, "lore_bible.txt")
    
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("=== LORE BIBLE ===\n")
        f.write("Generated from Game Data\n\n")
        
        # 1. ENEMIES
        f.write("--- BESTIARY ---\n\n")
        for enemy in MONSTER_TEMPLATES:
            f.write(f"[Enemy] {enemy.name}\n")
            
            if hasattr(enemy, "desc") and enemy.desc:
                f.write(f"Desc: {enemy.desc}\n")
            
            if hasattr(enemy, "titles") and enemy.titles:
                for t in enemy.titles:
                    f.write(f"Flavor: \"{t}\"\n")
                    
            if hasattr(enemy, "narrative_intro") and enemy.narrative_intro:
                f.write(f"Intro: \"{enemy.narrative_intro}\"\n")
            
            f.write("\n")
            
        # 2. LEGENDARY ARSENAL
        f.write("--- LEGENDARY ARSENAL ---\n\n")
        for data in LEGENDARY_ARSENAL:
            f.write(f"[Legendary] {data.get('name')}\n")
            f.write(f"Description: {data.get('desc')}\n")
            if 'lore' in data:
                f.write(f"Lore: \"{data['lore']}\"\n")
            if 'effect' in data:
                f.write(f"Effect: {data['effect']}\n")
            f.write("\n")
        
        # 3. CONSUMABLES
        f.write("--- CONSUMABLES ---\n\n")
        for c in CONSUMABLES_DATA:
            f.write(f"[Item] {c.get('name')}\n")
            f.write(f"Visual: \"{c.get('visual_description')}\"\n")
            f.write(f"Use: {c.get('logical_use')}\n")
            f.write("\n")
                
        # 4. RANDOM AFFIXES
        f.write("--- MAGIC ADJECTIVES ---\n\n")
        for rarity, adjs in ADJECTIVES.items():
            f.write(f"[{rarity.value}] {', '.join(adjs)}\n")
        f.write("\n")
                
    print(f"Successfully exported lore to {output_file}")

if __name__ == "__main__":
    main()
