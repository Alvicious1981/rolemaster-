import streamlit as st
import time
from game.narrator import GameLoop
from game import mechanics
from game.persistence import SaveManager

# Page Config
st.set_page_config(page_title="AI RPG", layout="wide", page_icon="⚔️")

# Custom CSS for "Dark Mode" console feel
st.markdown("""
<style>
    .stTextInput > div > div > input {
        background-color: #2b2b2b;
        color: #00ff00;
        font-family: 'Courier New', Courier, monospace;
    }
    .stMarkdown {
        font-family: 'Georgia', serif;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Session State
if "game_loop" not in st.session_state:
    st.session_state.game_loop = GameLoop()
    st.session_state.save_manager = SaveManager()
    st.session_state.chat_history = []
    st.session_state.initialized = False
    st.session_state.show_level_up = False

game = st.session_state.game_loop

# ==========================================
# SIDEBAR: CHARACTER SHEET
# ==========================================
with st.sidebar:
    st.title("🛡️ Character Sheet")
    
    if st.session_state.initialized:
        # --- SIDEBAR: CHARACTER INFO ---
        st.header(f"🧝 {game.player.name}")
        st.caption(f"Lvl {game.player.level} {game.player.race} {game.player.profession}")
        
        # TALENT SELECTION LOGIC
        # Rule: You get 1 talent at lvl 2, 4, 6.
        # Talent Tree is in models.TALENT_TREE
        needed_talents = 0
        if game.player.level >= 2: needed_talents += 1
        if game.player.level >= 4: needed_talents += 1
        if game.player.level >= 6: needed_talents += 1
        
        active_talents_count = len(game.player.talents)
        
        if active_talents_count < needed_talents:
            st.warning("✨ Talent Available!")
            
            # Determine which level we are picking for
            # 0 existing -> Picking Lvl 2
            # 1 existing -> Picking Lvl 4
            # 2 existing -> Picking Lvl 6
            target_level_map = {0: 2, 1: 4, 2: 6}
            target_level = target_level_map.get(active_talents_count, 2)
            
            # Get data
            from game.models import TALENT_TREE
            options = TALENT_TREE.get(target_level, [])
            
            st.markdown(f"**Choose Level {target_level} Talent:**")
            
            # Helper to format proper labels
            def format_talent(t):
                return f"{t.name} ({t.archetype}): {t.description}"
                
            choice = st.radio("Select Talent:", options, format_func=format_talent, key=f"talent_choice_{target_level}")
            
            if st.button("Learn Talent"):
                game.player.talents.append(choice.id)
                st.toast(f"Learned {choice.name}!", icon="🎓")
                
                # Apply Immediate Passives (HP)
                if choice.id == "titans_blood":
                     game.player.max_hp += 10
                     game.player.current_hp += 10
                     
                st.experimental_rerun()
            
            st.divider()

        player = game.player # Keep this for existing logic that uses 'player'
        
        # Vitals (Custom CSS Bar)
        hp_pct = max(0, min(1.0, player.current_hp / player.max_hp)) if player.max_hp > 0 else 0
        hp_color = "#32cd32" # Lime Green
        if hp_pct < 0.5: hp_color = "#ffa500" # Orange
        if hp_pct < 0.2: hp_color = "#ff4500" # Red
        
        st.markdown(f"""
        <div style="background-color: #444; border-radius: 5px; padding: 3px;">
            <div style="background-color: {hp_color}; width: {int(hp_pct*100)}%; height: 20px; border-radius: 3px; text-align: center; color: white; font-weight: bold; font-size: 12px; transition: width 0.5s;">
                {player.current_hp} / {player.max_hp} HP
            </div>
        </div>
        """, unsafe_allow_html=True)
        # st.progress(hp_pct, text=f"HP: {player.current_hp}/{player.max_hp}")
        
        st.metric("Level", player.level)
        st.metric("Gold", f"{player.gold} 💰")
        st.metric("Fate Points", player.fate_points, help="Rerolls available")
        
        # XP
        xp_pct = max(0, min(1.0, player.current_xp / player.next_level_xp)) if player.next_level_xp > 0 else 0
        st.progress(xp_pct, text=f"XP: {player.current_xp}/{player.next_level_xp}")
        
        if player.development_points > 0:
            st.warning(f"DP Available: {player.development_points}")
            if st.button("🔥 Level Up / Spend DP"):
                st.session_state.show_level_up = True
                st.experimental_rerun()
        
        # Attributes
        with st.expander("Attributes", expanded=False):
            stats = player.attributes
            c1, c2 = st.columns(2)
            c1.metric("STR", stats.strength)
            c1.metric("AGI", stats.agility)
            c1.metric("CON", stats.constitution)
            c2.metric("INT", stats.intelligence)
            c2.metric("INTU", stats.intuition)
            c2.metric("PRE", stats.presence)
            
        # Inventory
        with st.expander("Equipment & Inventory", expanded=False):
            st.write(f"**Main Hand**: {player.equipped_weapon.name if player.equipped_weapon else 'None'}")
            st.write(f"**Body**: {player.equipped_armor.name if player.equipped_armor else 'Clothes'}")
            st.divider()
            
            # Rarity Colors
            RARITY_COLORS = {
                "Common": "#bebebe",
                "Uncommon": "#1eff00",
                "Rare": "#0070dd",
                "Epic": "#a335ee",
                "Legendary": "#ff8000"
            }
            
            if not player.inventory:
                st.caption("Empty")
            else:
                # Inventory 2.0: Tabs
                tab_all, tab_wep, tab_arm = st.tabs(["🎒 All", "⚔️ Weapons", "🛡️ Armor"])
                
                # Shared Logic
                c_sort, c_pad = st.columns([2, 3])
                sort_method = c_sort.selectbox("Sort By", ["Rarity (High)", "Value (High)", "Power (High)", "Newest"])
                
                RARITY_SCORE = {"Legendary": 5, "Epic": 4, "Rare": 3, "Uncommon": 2, "Common": 1}
                
                if sort_method == "Rarity (High)":
                    sorted_inv = sorted(player.inventory, key=lambda x: (RARITY_SCORE.get(x.rarity.value, 0), x.value), reverse=True)
                elif sort_method == "Value (High)":
                    sorted_inv = sorted(player.inventory, key=lambda x: x.value, reverse=True)
                elif sort_method == "Power (High)":
                    # Sort by max(damage, defensive_bonus)
                    sorted_inv = sorted(player.inventory, key=lambda x: max(getattr(x, 'damage', 0), getattr(x, 'defensive_bonus', 0)), reverse=True)
                else: # Newest
                    sorted_inv = list(reversed(player.inventory))

                def render_item_row(item, idx, cat_filter=None):
                    # Filter
                    if cat_filter == "Weapon" and item.__class__.__name__ != "Weapon": return
                    if cat_filter == "Armor" and item.__class__.__name__ != "Armor": return

                    # Colors
                    color = RARITY_COLORS.get(item.rarity.value, "#ffffff")
                    
                    # Comparison Logic
                    comp_text = ""
                    if item.__class__.__name__ == "Weapon":
                        equipped = player.equipped_weapon
                        diff = item.damage - (equipped.damage if equipped else 0)
                        if diff > 0: comp_text = f"<span style='color:#00ff00'>(+{diff} Dmg)</span>"
                        elif diff < 0: comp_text = f"<span style='color:#ff4444'>({diff} Dmg)</span>"
                    elif item.__class__.__name__ == "Armor":
                        equipped = player.equipped_armor
                        equipped_db = equipped.defensive_bonus if equipped else 0
                        diff = item.defensive_bonus - equipped_db
                        if diff > 0: comp_text = f"<span style='color:#00ff00'>(+{diff} DB)</span>"
                        elif diff < 0: comp_text = f"<span style='color:#ff4444'>({diff} DB)</span>"

                    # Stats Display
                    stats_str = ""
                    if hasattr(item, 'damage'): stats_str = f"Damage: {item.damage}"
                    if hasattr(item, 'defensive_bonus'): stats_str = f"DB: {item.defensive_bonus}"

                    # Layout
                    with st.container():
                        c_info, c_act = st.columns([3, 2])
                        
                        # Info Column
                        with c_info:
                            st.markdown(f"**<span style='color:{color}'>{item.name}</span>**", unsafe_allow_html=True)
                            st.caption(f"{item.rarity.value} {item.__class__.__name__} | {stats_str} {comp_text}", unsafe_allow_html=True)

                        # Action Column
                        with c_act:
                            c_eq, c_sell = st.columns(2)
                            
                            # Equip / Use Button
                            # Check if already equipped
                            is_equipped = (item == player.equipped_weapon) or (item == player.equipped_armor)
                            
                            if is_equipped:
                                c_eq.button("✅ Equipped", key=f"eq_{idx}", disabled=True)
                            elif item.__class__.__name__ == "Consumable":
                                if c_eq.button("🧪 Use", key=f"use_{idx}"):
                                    msg = mechanics.use_consumable(player, item)
                                    st.toast(msg, icon="🧪")
                                    st.experimental_rerun()
                            else:
                                if c_eq.button("Equip", key=f"eq_{idx}"):
                                    msg = mechanics.equip_item(player, item)
                                    st.toast(msg)
                                    st.experimental_rerun()
                                    
                            # Sell Button
                            sell_val = int(item.value * 0.3)
                            if c_sell.button(f"💰 {sell_val}g", key=f"sell_{idx}", help=f"Value: {item.value}g"):
                                if is_equipped:
                                    st.error("Unequip first!")
                                else:
                                    player.gold += sell_val
                                    player.inventory.remove(item)
                                    st.toast(f"Sold {item.name} for {sell_val} gold.")
                                    st.experimental_rerun()
                        st.divider()

                with tab_all:
                    for i, item in enumerate(sorted_inv): render_item_row(item, i)
                with tab_wep:
                    for i, item in enumerate(sorted_inv): render_item_row(item, i, "Weapon")
                with tab_arm:
                    for i, item in enumerate(sorted_inv): render_item_row(item, i, "Armor")

        # 1. Location Actions
        # These appear at the top of the expander or outside it for visibility
        current_x, current_y = game.gamestate.player_x, game.gamestate.player_y
        tile = game.gamestate.world_map.get_tile(current_x, current_y)
        
        if tile.type.value == "Ruins":
            st.info("You are at Ancient Ruins.")
            if st.button("🏛️ Scavenge Ruins"):
                outcome = random.choice(["item", "gold", "trap", "nothing"])
                if outcome == "item":
                    from game.loot import _create_loot_item
                    item = _create_loot_item(game.player.level + 2)
                    game.player.inventory.append(item)
                    st.toast(f"Found {item.name}!", icon="🎁")
                elif outcome == "gold":
                    g = random.randint(50, 200)
                    game.player.gold += g
                    st.toast(f"Found {g} Gold!", icon="💰")
                elif outcome == "trap":
                    dmg = int(game.player.max_hp * 0.15)
                    game.player.current_hp -= dmg
                    st.toast(f"Trap! Took {dmg} damage.", icon="💥")
                else:
                    st.toast("Found nothing but dust.", icon="💨")
                st.experimental_rerun()

        elif tile.type.value == "Tower":
            st.info("You are at a Watchtower.")
            if st.button("🗼 Climb & Scout"):
                game.gamestate.world_map.reveal_radius(game.gamestate.player_x, game.gamestate.player_y, radius=4)
                st.toast("Map updated! Area revealed.", icon="🗺️")
                st.experimental_rerun()
                
        elif tile.type.value == "Dungeon":
             if st.button("💀 Enter Dungeon"):
                game.process_turn("Trigger Dungeon")
                st.toast("You enter the dark depths...")
                st.experimental_rerun()
                
        # DUNGEON TILE INTERACTIONS (Inside Dungeon)
        if game.gamestate.in_dungeon:
            # We are ON the tile.
            if tile.type.value == "Chest":
                if not tile.loot_claimed:
                    if st.button("📦 Open Chest"):
                        tile.loot_claimed = True
                        # Key Logic
                        found_key = False
                        if not game.gamestate.dungeon_flags.get("boss_key", False):
                             # 30% chance or guaranteed if last chest?
                             if random.random() < 0.40:
                                 game.gamestate.dungeon_flags["boss_key"] = True
                                 found_key = True
                                 st.toast("🔑 Found BOSS KEY!", icon="🗝️")
                        
                        if not found_key:
                             # Gold/Item
                             g = random.randint(20, 100)
                             game.player.gold += g
                             st.toast(f"Found {g} Gold.", icon="💰")
                        st.experimental_rerun()
                else:
                    st.caption("Empty Chest.")
            
            elif tile.type.value == "Boss Lair":
                # Check Lock
                if tile.is_locked:
                    st.error("🔒 The Lair is Locked.")
                    if game.gamestate.dungeon_flags.get("boss_key", False):
                         if st.button("🗝️ Unlock with Boss Key"):
                             tile.is_locked = False
                             st.toast("Unlocked the Lair!", icon="🔓")
                             st.experimental_rerun()
                    else:
                         st.caption("Find the Key in a Chest.")
                else:
                    if st.button("👹 CHALLENGE BOSS"):
                        game.process_turn("Trigger Boss") # Needs implementation in game loop or just direct
                        # Direct trigger for now:
                        # Create Boss
                        from game.bestiary import create_enemy, EnemyTier
                        boss = create_enemy(game.player.level + 2, tier=EnemyTier.BOSS)
                        game.current_enemy = boss
                        game.gamestate.in_combat = True
                        st.toast(f"BOSS FIGHT: {boss.name}", icon="⚔️")
                        st.experimental_rerun()

        # 2. Quest Log
        with st.expander("📜 Quest Log", expanded=False):
            if not game.gamestate.quest_log:
                st.caption("No active quests.")
                if st.button("Request Guild Work"):
                    from game.quests import QuestManager
                    new_q = QuestManager.generate_random_quest(player.level)
                    game.gamestate.quest_log.append(new_q)
                    st.toast(f"Quest Accepted: {new_q.title}")
                    st.experimental_rerun()
            else:
                for q in game.gamestate.quest_log:
                    icon = "✅" if q.is_completed else "⚔️"
                    st.write(f"**{icon} {q.title}**")
                    st.caption(q.description)
                    if q.target_enemy:
                        st.progress(min(1.0, q.current_count / max(1, q.target_count)), f"{q.current_count}/{q.target_count}")
                    st.divider()

        # Persistence Actions
        st.divider()
        c_save, c_load = st.columns(2)
        if c_save.button("Save Game"):
            st.session_state.save_manager.save_game(game.gamestate, player)
            st.toast("Game Saved!")
        
        if c_load.button("Load Game"):
           gs, pl = st.session_state.save_manager.load_game()
           if gs and pl:
               st.session_state.game_loop.gamestate = gs
               st.session_state.game_loop.player = pl
               st.session_state.initialized = True
               st.session_state.chat_history.append({"role": "assistant", "content": "Game Reloaded."})
               st.experimental_rerun()

        # DEBUG TOOLS
        st.divider()
        with st.expander("⚠️ DEBUG TOOLS", expanded=True):
             if st.button("Force Boss (New 5)"):
                 from game.bestiary import MONSTER_TEMPLATES, scale_enemy, EnemyTier
                 import random
                 
                 # New Templates
                 new_bosses = [
                     "Crimson Weaver", "Corpse Amalgam", "Void Sentinel", 
                     "Rotting Colossus", "Whispering Shade"
                 ]
                 
                 candidates = [m for m in MONSTER_TEMPLATES if m.name in new_bosses]
                 if not candidates:
                     st.error("New Boss templates not found in Bestiary!")
                 else:
                     template = random.choice(candidates)
                     boss = scale_enemy(template, player.level, EnemyTier.BOSS)
                     game.current_enemy = boss
                     
                     # Narrative Trigger
                     intro = game.narrator.narrate_boss_intro(boss)
                     st.session_state.chat_history.append({"role": "assistant", "content": f"⚠️ **DEBUG FORCE:** A {boss.name} appears!\n*{intro}*"})
                     st.experimental_rerun()
            
             if st.button("🧪 Give Consumables"):
                 from game.loot import CONSUMABLES_DATA, Rarity, Consumable
                 for data in CONSUMABLES_DATA:
                     c = Consumable(
                        name=data['name'], 
                        description=f"{data['visual_description']} ({data['logical_use']})", 
                        rarity=Rarity.COMMON, 
                        value=data.get('value', 20), 
                        weight=data.get('weight', 0.5),
                        effect_type=data['effect_type'],
                        target_status=data['target_status'],
                        duration=data.get('duration', 0),
                        heal_amount=data.get('heal_amount', 0)
                     )
                     game.player.inventory.append(c)
                 st.toast("Granted 4 Consumables")
                 st.experimental_rerun()
            
    else:
        st.info("Created Character to see stats.")

# ==========================================
# MAIN: GAMEPLAY
# ==========================================

if st.session_state.get('show_level_up', False) and st.session_state.initialized:
    st.title("🔥 Character Growth")
    player = game.player
    st.write(f"**Development Points Remaining: {player.development_points}**")
    
    c1, c2 = st.columns(2)
    
    with c1:
        st.subheader("Attributes")
        st.info("Cost: 1 DP per increase (d10 roll max 100)")
        stats = player.attributes
        
        # Helper to render stat row
        def stat_row(label, val, attr_name):
            col_txt, col_btn = st.columns([3, 1])
            col_txt.write(f"**{label}**: {val}")
            if player.development_points > 0:
                if col_btn.button("➕", key=f"btn_stat_{attr_name}"):
                    msg = mechanics.spend_dp(player, 'stat', attr_name)
                    st.toast(msg)
                    st.experimental_rerun()

        stat_row("Strength", stats.strength, "strength")
        stat_row("Agility", stats.agility, "agility")
        stat_row("Constitution", stats.constitution, "constitution")
        stat_row("Intelligence", stats.intelligence, "intelligence")
        stat_row("Intuition", stats.intuition, "intuition")
        stat_row("Presence", stats.presence, "presence")

    with c2:
        st.subheader("Skills")
        st.info("Cost: 1 DP per Rank")
        
        # Existing Skills
        for skill_name, skill_obj in player.skills.items():
            col_txt, col_btn = st.columns([3, 1])
            col_txt.write(f"**{skill_name}**: Ranks {skill_obj.ranks}")
            if player.development_points > 0:
                if col_btn.button("➕", key=f"btn_skill_{skill_name}"):
                    msg = mechanics.spend_dp(player, 'skill', skill_name)
                    st.toast(msg)
                    st.experimental_rerun()
        
        # New Skill
        st.divider()
        new_skill = st.text_input("Learn New Skill (Name)")
        if new_skill and st.button("Learn/Improve"):
             msg = mechanics.spend_dp(player, 'skill', new_skill)
             st.toast(msg)
             st.experimental_rerun()

    st.divider()
    if st.button("🔙 Return to Adventure"):
        st.session_state.show_level_up = False
        st.experimental_rerun()

elif not st.session_state.initialized:
    st.header("Create your Hero")
    
    with st.form("char_creation"):
        name = st.text_input("Name", value="Wanderer")
        
        c_race, c_class = st.columns(2)
        race = c_race.selectbox("Race", ["Human", "Dwarf", "Elf", "Orc"])
        
        # Expanded Professions
        classes = ["Fighter", "Thief", "Mage", "Ranger", "Cleric", "Monk", "Druid", "Bard"]
        profession = c_class.selectbox("Profession", classes)
        
        background = st.text_area("Background", value="A seeker of fortune...")
        
        submitted = st.form_submit_button("Start Adventure")
        
        if submitted:
            # Init Logic
            stats = mechanics.generate_attributes()
            game.player.name = name
            game.player.race = race # Set Race
            game.player.profession = profession
            game.player.attributes = stats
            
            # Apply Race Bonuses
            mechanics.apply_race_bonuses(game.player)
            
            game.player.titles.append(f"Background: {background}")
            # Max HP calculated in apply_race_bonuses
            game.player.current_hp = game.player.max_hp
            
            # Intro
            intro_prompt = f"The player is {game.player.name}, a {game.player.profession}. Background: {background}. Start the adventure in a mysterious location."
            intro_text = game.narrator.narrate_generic(intro_prompt, game.gamestate)
            
            st.session_state.chat_history.append({"role": "assistant", "content": intro_text})
            st.session_state.initialized = True
            st.experimental_rerun()

else:
    # ----------------------------------------------------
    # VISUAL HUD (Aggressive Polish)
    # ----------------------------------------------------
    if game.current_enemy:
        st.divider()
        
        # VERSUS HEADER
        c_p_hud, c_vs, c_e_hud = st.columns([4, 1, 4])
        
        with c_p_hud:
            st.markdown(f"<h3 style='text-align:right'>{game.player.name}</h3>", unsafe_allow_html=True)
            p_hp_pct = max(0, min(1.0, game.player.current_hp / max(1, game.player.max_hp)))
            st.markdown(f"""
            <div style="background-color: #333; border-radius: 5px; width: 100%; display: flex; justify-content: flex-end;">
                <div style="background-color: #32cd32; width: {int(p_hp_pct*100)}%; height: 15px; border-radius: 5px; transition: width 0.3s;"></div>
            </div>
            <div style="text-align: left; color: #aaa; font-size: 0.8em;">
                HP: {game.player.current_hp}/{game.player.max_hp}
            </div>
            """, unsafe_allow_html=True)
            
            # Status Effects
            if game.player.status_effects:
                badges = []
                for s in game.player.status_effects:
                     badges.append(f"<span style='background-color:#552222; padding:2px 6px; border-radius:4px; font-size:0.7em'>🩸 {s.name} ({s.duration})</span>")
                st.markdown(" ".join(badges), unsafe_allow_html=True)

        with c_vs:
            st.markdown("<h2 style='text-align:center; color:#555'>VS</h2>", unsafe_allow_html=True)

        with c_e_hud:
            # Name & Tier Badge
            tier_badge = ""
            if game.current_enemy.tier.value == "Elite": tier_badge = "🔥"
            if game.current_enemy.tier.value == "Boss": tier_badge = "☠️ BOSS"
            
            st.markdown(f"<h3>{game.current_enemy.name} <span style='font-size:0.6em'>{tier_badge}</span></h3>", unsafe_allow_html=True)
            
            # HP Bar
            e_hp_pct = max(0, min(1.0, game.current_enemy.current_hp / max(1, game.current_enemy.max_hp)))
            bar_color = "#ff4444" 
            st.markdown(f"""
            <div style="background-color: #333; border-radius: 5px; width: 100%;">
                <div style="background-color: {bar_color}; width: {int(e_hp_pct*100)}%; height: 15px; border-radius: 5px; transition: width 0.3s;"></div>
            </div>
            <div style="text-align: right; color: #aaa; font-size: 0.8em;">
                HP: {game.current_enemy.current_hp}/{game.current_enemy.max_hp}
            </div>
            """, unsafe_allow_html=True)
            
        # BOSS ALERT
        if game.current_enemy.tier.value in ["Boss", "Elite"] and game.current_enemy.current_hp == game.current_enemy.max_hp:
             st.error(f"⚠️ **WARNING: A {game.current_enemy.tier.value.upper()} ENEMY HAS APPEARED!** ⚠️")

    # ----------------------------------------------------
    # Chat History
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            # Split content if it has mechanical markers
            # For now, just render normally, but we add visual flair
            content = msg["content"]
            
            # Highlight Narrator blocks?
            if msg["role"] == "assistant":
                st.markdown(f"<div style='border-left: 2px solid #555; padding-left: 10px;'>{content}</div>", unsafe_allow_html=True)
            else:
                st.markdown(content)

            if "image" in msg and msg["image"]:
                 st.image(msg["image"]) 
            
            # MECHANICAL LOG (Collapsible)
            if "debug" in msg and msg["debug"]:
                d = msg["debug"]
                # Try to use Event if available
                event = d.get("event")
                title = f"🎲 Roll: {d.get('net_roll', '?')} | Dmg: {d.get('damage', 0)}"
                if event: title = f"🎲 {event.attacker_name} vs {event.target_name}: {event.damage} dmg"
                
                with st.expander(title):
                    if event:
                        st.caption(f"Action: {event.action_type} ({event.weapon_name})")
                        st.caption(f"Roll: {event.roll_total}")
                        st.caption(f"Result: {event.damage} Damage {'(CRIT)' if event.is_crit else ''}")
                        if event.flavor_tags: st.caption(f"Tags: {', '.join(event.flavor_tags)}")
                    else:
                        # Fallback
                        st.caption(f"Roll: {d.get('raw_roll')} (Net: {d.get('net_roll')})")
                        st.caption(f"Damage: {d.get('damage')}")
                        if d.get('crit_severity'):
                             st.error(f"Critical Severity: {d.get('crit_severity')}") 

    # Action Logic Wrapper
    def process_player_action(action_text):
        st.session_state.chat_history.append({"role": "user", "content": action_text})
        with st.spinner("Imagine Engine Running..."):
            output = game.process_turn(action_text)
            
            # 1. Notifications (Toasts)
            if "notifications" in output:
                for note in output["notifications"]:
                    st.toast(note, icon="🔔")

            # 2. End of Turn Maintenance (Status Effects)
            # Process for Player
            p_logs = mechanics.process_end_of_turn(game.player, game.gamestate)
            for log in p_logs:
                st.toast(log, icon="🩸")
                st.session_state.chat_history.append({"role": "assistant", "content": f"*{log}*"})
                
            # Process for Enemy (if exists)
            if game.current_enemy:
                e_logs = mechanics.process_end_of_turn(game.current_enemy, game.gamestate)
                for log in e_logs:
                     st.session_state.chat_history.append({"role": "assistant", "content": f"*{game.current_enemy.name}*: {log}"})
            maint_msgs = mechanics.process_end_of_turn(game.gamestate, game.player)
            full_text = output["text"]
            if maint_msgs:
                full_text += "\n\n" + "\n".join([f"_{m}_" for m in maint_msgs])
            
            # Store in history. 
            # We add a hidden field 'debug' to history so we can modify the render loop to show it
            msg_obj = {
                "role": "assistant", 
                "content": full_text, 
                "image": output.get("image"),
                "debug": output.get("combat_debug")
            }
            st.session_state.chat_history.append(msg_obj)

    # ACTION BAR
    is_combat = game.game_loop.current_enemy is not None
    
    st.divider()
    c_actions = st.container()
    
    with c_actions:
        if is_combat:
            # Check Stun
            can_act = mechanics.process_start_turn(game.player)
            
            # SAGE TALENT: Mind Over Matter
            # Can cast while stunned (+5 PP).
            can_cast_stunned = False
            if not can_act and "mind_over_matter" in game.player.talents:
                can_cast_stunned = True
            
            if not can_act and not can_cast_stunned:
                st.error("🚫 YOU ARE STUNNED! Unable to act this turn.")
                if st.button("End Stunned Turn"):
                    process_player_action("Pass (Stunned)")
                    st.experimental_rerun()
            else:
                col1, col2, col3, col4 = st.columns(4)
                if can_act:
                    if col1.button("⚔️ Attack", use_container_width=True):
                        process_player_action("attack")
                        st.experimental_rerun()
                        
                # Cast Button (Enabled if can_act OR can_cast_stunned)
                if col2.button("🔥 Cast Spell", use_container_width=True, disabled=False): # Logic handled in process? No, button availability
                    # If stunned, we pass a flag or handle inside
                    if not can_act and can_cast_stunned:
                         # Pay text penalty? handled/shown in result
                         pass 
                    process_player_action("cast_spell") # Generalized key
                    st.experimental_rerun()
                     
                if can_act:
                    if col3.button("💨 Flee", use_container_width=True):
                        process_player_action("flee")
                        st.experimental_rerun()
        else:
            # Map Controls
            c_map, c_controls = st.columns([3, 2])
            
            with c_map:
                st.subheader("🗺️ World Map")
                # Render Grid
                if game.gamestate.world_map:
                    # Create visual grid
                    matrix = game.gamestate.world_map.to_matrix()
                    
                    # Highlight Player
                    px, py = game.gamestate.player_x, game.gamestate.player_y
                    matrix[py][px] = "🧙‍♂️"
                    
                    # Joining for display
                    map_str = "\n".join(["".join(row) for row in matrix])
                    st.code(map_str, language=None)
                else:
                    st.warning("Map not initialized.")

            with c_controls:
                st.write("**Navigation**")
                c_n1, c_n2, c_n3 = st.columns(3)
                if c_n2.button("⬆️ North"):
                    res = game.try_move(0, -1)
                    st.session_state.chat_history.append({"role": "assistant", "content": res["text"]})
                    for n in res["notifications"]: st.toast(n)
                    st.experimental_rerun()
                    
                c_w, c_c, c_e = st.columns(3)
                if c_w.button("⬅️ West"):
                    res = game.try_move(-1, 0)
                    st.session_state.chat_history.append({"role": "assistant", "content": res["text"]})
                    for n in res["notifications"]: st.toast(n)
                    st.experimental_rerun()
                
                if c_e.button("➡️ East"):
                    res = game.try_move(1, 0)
                    st.session_state.chat_history.append({"role": "assistant", "content": res["text"]})
                    for n in res["notifications"]: st.toast(n)
                    st.experimental_rerun()
                    
                c_s1, c_s2, c_s3 = st.columns(3)
                if c_s2.button("⬇️ South"):
                    res = game.try_move(0, 1)
                    st.session_state.chat_history.append({"role": "assistant", "content": res["text"]})
                    for n in res["notifications"]: st.toast(n)
                    st.experimental_rerun()
                
                st.caption(f"Location: {game.gamestate.player_x}, {game.gamestate.player_y}")

                # Context Actions
                tile = game.gamestate.world_map.get_tile(game.gamestate.player_x, game.gamestate.player_y)
                if tile:
                    st.divider()
                    if tile.type.value == "City":
                        st.subheader("City Services")
                        
                        # --- TEMPLE (Healing) ---
                        with st.container():
                            c_icon, c_bar, c_act = st.columns([1, 6, 3])
                            c_icon.markdown("### 🏥")
                            with c_bar:
                                 st.write("**Temple of Life**")
                                 hp_pct = max(0.0, min(1.0, game.player.current_hp / game.player.max_hp))
                                 st.progress(hp_pct, f"HP: {game.player.current_hp}/{game.player.max_hp}")
                            with c_act:
                                 cost = 50
                                 if game.player.current_hp < game.player.max_hp:
                                     if st.button(f"Heal ({cost}g)", key="btn_heal"):
                                         if game.player.gold >= cost:
                                             game.player.gold -= cost
                                             game.player.current_hp = game.player.max_hp
                                             st.toast("The divine light restores you!", icon="✨")
                                             st.experimental_rerun()
                                         else:
                                             st.error("Need Gold!")
                                 else:
                                     st.caption("Healthy")

                        # --- BLACKSMITH (Shop & Forge) ---
                        st.divider()
                        with st.container():
                            c_icon, c_desc, c_act = st.columns([1, 6, 3])
                            c_icon.markdown("### ⚒️")
                            with c_desc:
                                st.write("**Ironworks**")
                                st.caption("Purchase gear or Craft items.")
                            with c_act:
                                 # Shop Ticket
                                 gamble_cost = 100
                                 if st.button(f"Buy Item ({gamble_cost}g)", key="btn_gamble"):
                                     if game.player.gold >= gamble_cost:
                                         game.player.gold -= gamble_cost
                                         from game.loot import gamble_item
                                         item = gamble_item(game.player.level)
                                         game.player.inventory.append(item)
                                         st.toast(f"Forged: {item.name}", icon="🔥")
                                         st.experimental_rerun()
                                     else:
                                         st.error("Need Gold!")
                        
                        # CRAFTING UI
                        with st.expander("🔥 Enter the Forge (Crafting)"):
                            from game.crafting import RECIPES, can_craft, craft_item
                            
                            st.write("### Available Recipes")
                            for i, recipe in enumerate(RECIPES):
                                c_r1, c_r2 = st.columns([3, 1])
                                # Description
                                inputs_str = ", ".join([f"{k} x{v}" for k, v in recipe.inputs.items()])
                                c_r1.markdown(f"**{recipe.name}** ({recipe.cost_gold}g)")
                                c_r1.caption(f"Inputs: {inputs_str}")
                                
                                # Check requirements
                                craftable = can_craft(game.player.inventory, recipe, game.player.gold)
                                
                                if c_r2.button("Craft", key=f"craft_{i}", disabled=not craftable):
                                    if game.player.gold >= recipe.cost_gold:
                                        game.player.gold -= recipe.cost_gold
                                        msg = craft_item(game.player.inventory, recipe)
                                        st.toast(msg, icon="⚒️")
                                        st.experimental_rerun()

                        # --- ASCENSION HALL (Level 10+) ---
                        if game.player.level >= 10 and not game.player.secondary_class:
                            st.divider()
                            st.markdown("### 🏛️ Hall of Ascension")
                            st.info("You have reached the peak of mercenaries. Choose your destiny.")
                            
                            c_asc1, c_asc2 = st.columns(2)
                            
                            # Paladin
                            with c_asc1:
                                if st.button("🛡️ Paladin (+HP, -Dmg Taken)"):
                                    msg = mechanics.apply_ascension(game.player, "Paladin")
                                    st.toast(msg, icon="✨")
                                    st.experimental_rerun()
                                st.caption("Holy defender.")
                                
                                if st.button("🗡️ Assassin (+Crit Chance)"):
                                    msg = mechanics.apply_ascension(game.player, "Assassin")
                                    st.toast(msg, icon="💀")
                                    st.experimental_rerun()
                                st.caption("Master of shadows.")

                            with c_asc2:
                                if st.button("⚔️ Warlord (+Flat Dmg)"):
                                    msg = mechanics.apply_ascension(game.player, "Warlord")
                                    st.toast(msg, icon="🩸")
                                    st.experimental_rerun()
                                st.caption("Commander of war.")
                                
                                if st.button("🔮 Warlock (+Spell Power)"):
                                    msg = mechanics.apply_ascension(game.player, "Warlock")
                                    st.toast(msg, icon="🟣")
                                    st.experimental_rerun()
                                st.caption("Dark sorcerer.")


                        # --- INN (Rest) ---
                        st.divider()
                        with st.container():
                            c_icon, c_desc, c_act = st.columns([1, 6, 3])
                            c_icon.markdown("### 💤")
                            with c_desc:
                                st.write("**The Rusty Tankard**")
                                st.caption("Recover Fatigue & Status.")
                            with c_act:
                                if st.button("Rest (Free)", key="btn_rest"):
                                     game.player.current_pp = game.player.max_pp
                                     game.player.status_effects = []
                                     st.toast("You awaken refreshed!", icon="🛌")
                                     st.experimental_rerun()
                        
                        # --- QUEST BOARD ---
                        st.divider()
                        st.subheader("📜 Quest Board")
                        if not game.quest_manager.active_quests and not game.quest_manager.completed_quests:
                            st.info("No quests available. Perhaps explore the world?")
                        
                        for q in game.quest_manager.active_quests:
                            st.markdown(f"**{q.title}**")
                            st.caption(q.description)
                            st.progress(q.current_count / q.target_count, text=f"{q.current_count}/{q.target_count}")
                            st.write(f"Reward: {q.reward_gold}g, {q.reward_xp}xp")
                            if q.current_count >= q.target_count:
                                if st.button("🌟 Complete Quest", key=f"q_comp_{q.title}"):
                                     game.player.gold += q.reward_gold
                                     game.player.current_xp += q.reward_xp
                                     
                                     # Faction Logic
                                     faction_msg = ""
                                     if q.reward_faction:
                                         f_name, f_amt = q.reward_faction
                                         mechanics.modify_reputation(game.player, f_name, f_amt)
                                         faction_msg = f" | Rep: {f_name} +{f_amt}"
                                         
                                     game.quest_manager.complete_quest(q)
                                     mechanics.check_level_up(game.player)
                                     st.toast(f"Quest Complete! +{q.reward_gold}g +{q.reward_xp}xp{faction_msg}")
                                     st.experimental_rerun()
                                
                    elif tile.type.value == "Dungeon":
                         st.markdown("**Dungeon Actions**")
                         if st.button("💀 Enter Dungeon"):
                             st.toast("Entering Dungeon...")
                             # Trigger Elite Encounter
                             from game.bestiary import get_random_monster
                             from game.models import EnemyTier
                             
                             elite = get_random_monster(game.player.level)
                             # Force Elite/Boss
                             import random
                             elite_tier = EnemyTier.BOSS if random.random() < 0.2 else EnemyTier.ELITE
                             from game.bestiary import scale_enemy
                             # Rescale to ensure it is Elite/Boss
                             # Note: get_random_monster returns scaled, so we might need a raw template or just force properties
                             # Easier: Just modify the returned monster properties for visual flair or re-roll until Elite
                             
                             # Let's force it via a new call or just override
                             # Simply re-scaling might be tricky if we don't have the template. 
                             # Let's just create a new specialized function or loop re-roll.
                             # Simple retry:
                             while elite.tier not in [EnemyTier.ELITE, EnemyTier.BOSS]:
                                 elite = get_random_monster(game.player.level)
                             
                             game.current_enemy = elite
                             intro = game.narrator.narrate_boss_intro(elite)
                             st.session_state.chat_history.append({"role": "assistant", "content": f"You descend into the darkness.\n⚠️ **{elite.name}** guards the entrance!\n*{intro}*"})
                             st.experimental_rerun()

    # Celebration Trigger (Cheap way to detect legendary drop in last msg)
    if st.session_state.chat_history:
        last_msg = st.session_state.chat_history[-1]["content"]
        if "🌟 Legendary Loot Found!" in last_msg or "🏆 Quest Complete" in last_msg:
            st.balloons()

    # Generic Input
    if prompt := st.chat_input("What do you do?"):
        process_player_action(prompt)
        st.experimental_rerun() 

            
        # Check Death
        if game.player.current_hp <= 0:
            st.error("YOU HAVE DIED.")
            if st.button("Restart"):
                st.session_state.game_loop = GameLoop()
                st.session_state.initialized = False
                st.experimental_rerun()
