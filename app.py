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
        player = game.player
        st.subheader(f"{player.name}")
        st.caption(f"Lvl {player.level} {player.race} {player.profession}")
        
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
            
            # Sort: Legendary (4) -> Common (0)
            # We need to access the Enum value order or map it.
            # Simple map:
            RARITY_SCORE = {
                "Legendary": 5, "Epic": 4, "Rare": 3, "Uncommon": 2, "Common": 1
            }
            
            # Sort in place or creates new list? Sorted creates new.
            sorted_inv = sorted(player.inventory, key=lambda x: (RARITY_SCORE.get(x.rarity.value, 0), x.value), reverse=True)
            
            for idx, item in enumerate(sorted_inv):
                # We need original index for 'Equip' potentially? 
                # mechanic.equip_item takes the object, so index is just for Streamlit key uniqueness.
                color = RARITY_COLORS.get(item.rarity.value, "#ffffff")
                
                # Create detailed string
                details = ""
                if hasattr(item, 'damage'):
                    details = f"(Dmg: {item.damage})"
                elif hasattr(item, 'defensive_bonus'):
                    details = f"(DB: {item.defensive_bonus})"
                
                # UI Row
                c_txt, c_btn = st.columns([3, 1])
                
                # Determine Rarity Color Helper
                r_val = item.rarity.value if hasattr(item.rarity, 'value') else str(item.rarity)
                color = RARITY_COLORS.get(r_val, "#ffffff")
                
                c_txt.markdown(f"<span style='color:{color}'>{item.name}</span> <span style='color:#777; font-size:0.8em'>{details}</span>", unsafe_allow_html=True)
                
                if c_btn.button("Equip", key=f"inv_{idx}"):
                    msg = mechanics.equip_item(player, item)
                    st.toast(msg)
                    st.experimental_rerun()

        # Quests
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
        profession = st.selectbox("Profession", ["Fighter", "Thief", "Mage", "Ranger", "Cleric"])
        background = st.text_area("Background", value="A seeker of fortune...")
        
        submitted = st.form_submit_button("Start Adventure")
        
        if submitted:
            # Init Logic
            stats = mechanics.generate_attributes()
            game.player.name = name
            game.player.profession = profession
            game.player.attributes = stats
            game.player.titles.append(f"Background: {background}")
            game.player.max_hp = mechanics.calculate_max_hp(stats.constitution, ranks=1)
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
            st.markdown(msg["content"])
            if "image" in msg and msg["image"]:
                 st.image(msg["image"]) 
            
            if "debug" in msg and msg["debug"]:
                with st.expander("🎲 Mechanical Details"):
                    d = msg["debug"]
                    # d keys: raw_roll, net_roll, damage, crit_severity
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

            # Turn End Maintenance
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
            col1, col2, col3, col4 = st.columns(4)
            if col1.button("⚔️ Attack", use_container_width=True):
                process_player_action("attack")
                st.experimental_rerun()
            if col2.button("🛡️ Defend", use_container_width=True):
                process_player_action("defend")
                st.experimental_rerun()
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

                        # --- BLACKSMITH (Shop) ---
                        st.divider()
                        with st.container():
                            c_icon, c_desc, c_act = st.columns([1, 6, 3])
                            c_icon.markdown("### ⚒️")
                            with c_desc:
                                st.write("**Ironworks**")
                                st.caption("Purchase unidentified gear.")
                            with c_act:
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
