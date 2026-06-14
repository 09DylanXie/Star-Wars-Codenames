import streamlit as st
import random

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Star Wars Codenames", page_icon="🌌", layout="wide")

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
        "words": [],
        "roles": [],
        "revealed": [False] * 25,
        "game_over": False,
        "winner": None,
        "initialized": False
    }

game_state = get_global_state()

# --- GAME DATA ---
WORDS = [
    "Anakin Skywalker", "Obi wan Kenobi", "Luke Skywalker", "C3PO", "R2D2", 
    "Han Solo", "Chewbacca", "Yoda", "Palpatine", "Darth Maul", 
    "Count Dooku", "General Grievous", "Leia Organa", "Imperial Star Destroyer", 
    "X-wing", "Y-wing", "Droid Tank", "Republic Gunship", "Venator Star Destroyer", 
    "Planetary Shields", "Ion Canon", "Turbo-laser battery", "Tie fighter", 
    "Lightsaber", "Blaster Rifle"
]

# Blue is permanently set to go first with 9 cards
ROLES_DISTRIBUTION = ["Blue"] * 9 + ["Red"] * 8 + ["Neutral"] * 7 + ["Assassin"] * 1
EMOJIS = {"Blue": "🟦", "Red": "🟥", "Neutral": "⬜", "Assassin": "⬛"}

# --- INITIALIZE GAME ---
def shuffle_new_game():
    game_state["words"] = random.sample(WORDS, 25)
    game_state["roles"] = random.sample(ROLES_DISTRIBUTION, 25)
    game_state["revealed"] = [False] * 25
    game_state["game_over"] = False
    game_state["winner"] = None
    game_state["initialized"] = True

if not game_state["initialized"]:
    shuffle_new_game()

def reveal_card(index):
    game_state["revealed"][index] = True

# --- HEADER ---
st.title("🌌 Star Wars Codenames")

# --- TABS ---
tab_game, tab_rules = st.tabs(["🎮 Game Board", "📜 Rules"])

# --- TAB 1: GAME BOARD ---
with tab_game:
    # Controls
    col_new, col_sync, col_mode = st.columns([1, 2, 1])
    with col_new:
        st.button("🔄 New Game / Shuffle", on_click=shuffle_new_game)
    with col_sync:
        st.button("📡 Sync Board Updates") 
    with col_mode:
        view_mode = st.radio("Select View:", ["Player View", "Spymaster View"], horizontal=True, label_visibility="collapsed")
    
    # --- MANUAL CHARACTER EDITOR ---
    with st.expander("✏️ Edit Characters"):
        st.write("Need to swap a card out? Select a current character and type a new name to replace it.")
        
        edit_col1, edit_col2, edit_col3 = st.columns([2, 2, 1])
        with edit_col1:
            char_to_replace = st.selectbox("Character to replace:", game_state["words"])
        with edit_col2:
            new_char_name = st.text_input("New character name:")
        with edit_col3:
            st.write("") # Vertical spacing alignment
            st.write("")
            if st.button("Update Card", use_container_width=True):
                if new_char_name:
                    idx = game_state["words"].index(char_to_replace)
                    game_state["words"][idx] = new_char_name
                    st.rerun()

    st.markdown("---")

    # Check Win/Loss conditions
    blue_revealed = sum(1 for i in range(25) if game_state["roles"][i] == "Blue" and game_state["revealed"][i])
    red_revealed = sum(1 for i in range(25) if game_state["roles"][i] == "Red" and game_state["revealed"][i])
    assassin_revealed = any(game_state["roles"][i] == "Assassin" and game_state["revealed"][i] for i in range(25))
    
    if not game_state["game_over"]:
        if assassin_revealed:
            game_state["game_over"] = True
            game_state["winner"] = "Assassin"
        elif blue_revealed == 9:
            game_state["game_over"] = True
            game_state["winner"] = "Blue"
        elif red_revealed == 8:
            game_state["game_over"] = True
            game_state["winner"] = "Red"
            
    # Trigger Animations
    if game_state["game_over"]:
        if game_state["winner"] == "Assassin":
            st.error("💥 YOU TRIGGERED THE ASSASSIN! The Sith have won. Game Over.")
            st.snow() 
        else:
            st.success(f"🏆 The {game_state['winner']} Team Wins! The Force is with you.")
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

# --- TAB 2: RULES ---
with tab_rules:
    st.header("How to Play Star Wars Codenames")
    st.subheader("Multiplayer Setup")
    st.write("Since you are playing across multiple computers, one person is hosting this app. The other players should navigate to the Host's Local IP address followed by `:8501` in their browser.")
    st.write("**Important:** When the Spymaster or another player clicks a card, hit the **'📡 Sync Board Updates'** button to see the latest changes on your screen!")