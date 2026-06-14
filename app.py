import streamlit as st
import random

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Custom Codenames", page_icon="🕵️", layout="wide")

# --- CUSTOM CSS FOR TAN HIGHLIGHTS ---
st.markdown("""
    <style>
    /* Change standard button borders and hover states to tan */
    div.stButton > button {
        border: 1px solid #D2B48C !important;
        transition: all 0.3s ease;
    }
    div.stButton > button:hover {
        border-color: #C19A6B !important; 
        color: #C19A6B !important;
    }
    div.stButton > button:focus:not(:active) {
        border-color: #C19A6B !important;
        color: #C19A6B !important;
        box-shadow: 0 0 0 0.2rem rgba(210, 180, 140, 0.25) !important;
    }
    </style>
""", unsafe_allow_html=True)

# --- MULTIPLAYER GLOBAL STATE ---
@st.cache_resource
def get_global_state():
    return {
        # Default starting words
        "words": [
            "Anakin Skywalker", "Obi wan Kenobi", "Luke Skywalker", "C3PO", "R2D2", 
            "Han Solo", "Chewbacca", "Yoda", "Palpatine", "Darth Maul", 
            "Count Dooku", "General Grievous", "Leia Organa", "Imperial Star", 
            "X-wing", "Y-wing", "Droid Tank", "Republic Gunship", "Venator Star", 
            "Planetary Shields", "Ion Canon", "Turbo-laser", "Tie fighter", 
            "Lightsaber", "Blaster Rifle"
        ],
        # Standard strict distribution: 9 Blue, 8 Red, 7 Neutral, 1 Black
        "roles": ["Blue"] * 9 + ["Red"] * 8 + ["Neutral"] * 7 + ["Assassin"] * 1,
        "revealed": [False] * 25,
        "game_over": False,
        "winner": None,
        "initialized": False
    }

game_state = get_global_state()

EMOJIS = {"Blue": "🟦", "Red": "🟥", "Neutral": "⬜", "Assassin": "⬛"}

# Initialize board on first load
if not game_state["initialized"]:
    random.shuffle(game_state["roles"])
    game_state["initialized"] = True

# --- HELPER FUNCTIONS ---
def reveal_card(index):
    game_state["revealed"][index] = True

def reset_board_state():
    game_state["revealed"] = [False] * 25
    game_state["game_over"] = False
    game_state["winner"] = None

def shuffle_colors_only():
    """Keeps the current custom words but reshuffles the standard colors."""
    random.shuffle(game_state["roles"])
    reset_board_state()

# --- HEADER ---
st.title("🕵️ Custom Codenames")

# --- TABS ---
tab_game, tab_editor, tab_rules = st.tabs(["🎮 Game Board", "✏️ Board Editor", "📜 Rules"])

# --- TAB 1: GAME BOARD ---
with tab_game:
    # Controls
    col_sync, col_mode = st.columns([3, 1])
    with col_sync:
        st.button("📡 Sync Board Updates (Click to see others' moves)") 
    with col_mode:
        view_mode = st.radio("Select View:", ["Player View", "Spymaster View"], horizontal=True, label_visibility="collapsed")
    
    st.markdown("---")

    # Check Win/Loss conditions
    blue_revealed = sum(1 for i in range(25) if game_state["roles"][i] == "Blue" and game_state["revealed"][i])
    red_revealed = sum(1 for i in range(25) if game_state["roles"][i] == "Red" and game_state["revealed"][i])
    assassin_revealed = any(game_state["roles"][i] == "Assassin" and game_state["revealed"][i] for i in range(25))
    
    # Calculate total required for each team based on current board setup
    total_blue = game_state["roles"].count("Blue")
    total_red = game_state["roles"].count("Red")

    if not game_state["game_over"]:
        if assassin_revealed:
            game_state["game_over"] = True
            game_state["winner"] = "Assassin"
        elif blue_revealed == total_blue and total_blue > 0:
            game_state["game_over"] = True
            game_state["winner"] = "Blue"
        elif red_revealed == total_red and total_red > 0:
            game_state["game_over"] = True
            game_state["winner"] = "Red"
            
    # Trigger Animations
    if game_state["game_over"]:
        if game_state["winner"] == "Assassin":
            st.error("💥 YOU TRIGGERED THE ASSASSIN! Game Over.")
            st.snow() 
        else:
            st.success(f"🏆 The {game_state['winner']} Team Wins!")
            st.balloons() 

    # Build the 5x5 Grid
    for row in range(5):
        cols = st.columns(5)
        for col_idx in range(5):
            idx = row * 5 + col_idx
            word = game_state["words"][idx]
            role = game_state["roles"][idx]
            revealed = game_state["revealed"][idx]
            
            with cols[col_idx]:
                if view_mode == "Spymaster View":
                    st.info(f"{EMOJIS[role]} **{word}**")
                else:
                    if revealed:
                        st.success(f"{EMOJIS[role]} **{word}**")
                    else:
                        st.button(word, key=f"btn_{idx}", on_click=reveal_card, args=(idx,), use_container_width=True, disabled=game_state["game_over"])
        st.write("") 

# --- TAB 2: BOARD EDITOR ---
with tab_editor:
    st.header("✏️ Manual Board Editor")
    st.write("Use this tool to type in custom words or manually assign colors to specific cards. Saving will instantly update the game for everyone connected.")
    
    # Quick Action: Shuffle colors without losing custom typed words
    if st.button("🔀 Randomize Colors (Keep Current Words)", type="primary"):
        shuffle_colors_only()
        st.success("Colors reshuffled successfully! Go to the Game Board to play.")
        st.rerun()
    
    st.markdown("---")

    # Manual form editor
    with st.form("manual_editor_form"):
        new_words = []
        new_roles = []
        
        # Build 5x5 layout for the editor
        for row in range(5):
            cols = st.columns(5)
            for col_idx in range(5):
                idx = row * 5 + col_idx
                with cols[col_idx]:
                    # Text box for custom word
                    w = st.text_input(f"Card {idx+1}", value=game_state["words"][idx], key=f"edit_w_{idx}")
                    # Dropdown for custom color
                    r = st.selectbox(f"Color {idx+1}", ["Blue", "Red", "Neutral", "Assassin"], 
                                     index=["Blue", "Red", "Neutral", "Assassin"].index(game_state["roles"][idx]),
                                     key=f"edit_r_{idx}", label_visibility="collapsed")
                    new_words.append(w)
                    new_roles.append(r)
        
        st.markdown("---")
        submitted = st.form_submit_button("💾 Save & Restart Game")
        
        if submitted:
            # Update the global state with manual inputs
            game_state["words"] = new_words
            game_state["roles"] = new_roles
            reset_board_state()
            st.success("Custom board saved and synced! Switch to the 'Game Board' tab to play.")

# --- TAB 3: RULES ---
with tab_rules:
    st.header("How to Play Codenames")
    st.subheader("Multiplayer Web Setup")
    st.write("Because this is hosted over the web, one person acts as the Host. Ensure all players hit the **'📡 Sync Board Updates'** button periodically to fetch the latest card clicks from other players.")
    
    st.subheader("Gameplay")
    st.write("1. **Spymaster View:** Only the Spymasters should switch to the 'Spymaster View'.")
    st.write("2. **Giving Clues:** The Spymaster gives a one-word clue and a number (e.g., *'Space, 2'*).")
    st.write("3. **Guessing:** Field Operatives use the 'Player View' to click the cards they think their Spymaster is hinting at.")