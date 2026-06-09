import streamlit as st
import os
import sys
from dotenv import load_dotenv

# Add the project root to sys.path so we can import from world, characters, etc.
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from world.manager import UniverseManager
from characters.generator import CharacterManager
from simulation.engine import SimulationEngine
import json

# Load environment variables
load_dotenv()

# Configure the main Streamlit page
st.set_page_config(
    page_title="UniverseForge AI",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    st.title("🌌 UniverseForge AI")
    st.write("Welcome to UniverseForge AI. Create living fictional universes where characters evolve independently and stories emerge naturally.")

    # Sidebar navigation
    st.sidebar.title("Navigation")
    
    # Check for API Key presence
    if not os.getenv("GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY") == "your_api_key_here":
        st.sidebar.error("⚠️ GEMINI_API_KEY is not set. Please update your .env file.")
    else:
        st.sidebar.success("✅ API Key Loaded")

    pages = [
        "Dashboard",
        "Create Universe",
        "Character Manager",
        "Simulation Engine",
        "Timeline & History"
    ]
    selection = st.sidebar.radio("Go to", pages)

    st.divider()
    
    # Initialize Managers
    universe_mgr = UniverseManager()
    
    # Page Routing
    if selection == "Dashboard":
        st.header("Universe Dashboard")
        st.info("Select or create a universe to view its current state.")
        universes = universe_mgr.list_universes()
        if universes:
            selected_univ = st.selectbox("Select Universe", universes)
            if selected_univ:
                data = universe_mgr.load_universe(selected_univ)
                st.json(data)
        else:
            st.warning("No universes found. Go to 'Create Universe' to start.")
            
    elif selection == "Create Universe":
        st.header("Create a New Universe")
        st.write("Define the rules, genre, and setting of your new world.")
        
        with st.form("create_universe_form"):
            name = st.text_input("Universe Name", "The Cyberpunk City")
            genre = st.text_input("Genre", "Sci-Fi / Cyberpunk")
            desc = st.text_area("World Description", "A neon-lit futuristic city where AI runs the corporations.")
            
            submitted = st.form_submit_button("Create Universe")
            if submitted:
                if name and genre and desc:
                    new_univ = universe_mgr.create_universe(name, genre, desc)
                    st.success(f"Universe '{name}' created successfully!")
                    st.json(new_univ)
                else:
                    st.error("Please fill in all fields.")
        
    elif selection == "Character Manager":
        st.header("Character Manager")
        st.write("Generate and manage the entities that populate your universe.")
        universes = universe_mgr.list_universes()
        if universes:
            selected_univ = st.selectbox("Select Universe for Context", universes)
            univ_data = universe_mgr.load_universe(selected_univ)
            context = f"Genre: {univ_data['genre']}. Description: {univ_data['world_description']}"
            
            tab1, tab2 = st.tabs(["Create Character", "Manage Characters"])
            
            with tab1:
                st.write("Current Characters in this Universe:")
                st.write(univ_data.get("characters", []))
                
                with st.form("generate_character_form"):
                    char_name = st.text_input("Character Name (Optional)", help="Leave blank for a random character, or enter a famous name like 'Tony Stark'")
                    submit_char = st.form_submit_button("Generate New Character")
                    
                    if submit_char:
                        with st.spinner("Generating character with AI..."):
                            try:
                                char_mgr = CharacterManager()
                                new_char = char_mgr.generate_character(context, char_name.strip())
                                
                                # Add character to universe
                                univ_data["characters"].append(new_char["id"])
                                universe_mgr.save_universe(selected_univ, univ_data)
                                
                                st.success(f"Character '{new_char['name']}' created!")
                                st.json(new_char)
                            except Exception as e:
                                st.error(f"Error: {str(e)}")
                                
            with tab2:
                char_mgr = CharacterManager()
                current_chars = univ_data.get("characters", [])
                
                if current_chars:
                    selected_char_id = st.selectbox("Select Character to View/Manage", current_chars)
                    if selected_char_id:
                        try:
                            char_details = char_mgr.load_character(selected_char_id)
                            st.subheader(char_details.get("name", selected_char_id))
                            st.json(char_details)
                            
                            if st.button("Delete Character", type="primary"):
                                univ_data["characters"].remove(selected_char_id)
                                universe_mgr.save_universe(selected_univ, univ_data)
                                char_mgr.delete_character(selected_char_id)
                                st.success(f"Deleted character {char_details.get('name', selected_char_id)}.")
                                st.rerun()
                        except Exception as e:
                            st.error(f"Could not load character {selected_char_id}: {str(e)}")
                else:
                    st.info("No characters exist in this universe yet.")
        else:
            st.warning("Please create a universe first.")
        
    elif selection == "Simulation Engine":
        st.header("Simulation Engine")
        st.write("Advance time and watch relationships, memories, and events unfold.")
        universes = universe_mgr.list_universes()
        if universes:
            selected_univ = st.selectbox("Select Universe to Simulate", universes)
            if st.button("Run Next Day"):
                with st.spinner("Simulating next day..."):
                    try:
                        sim_engine = SimulationEngine()
                        result = sim_engine.run_step(selected_univ)
                        st.success(f"Day {result['day']} completed!")
                        st.subheader("Story")
                        # Replace single newlines with double newlines so markdown doesn't clump them
                        formatted_story = result['story'].replace('\n', '\n\n')
                        # Remove quadruples if any were created
                        formatted_story = formatted_story.replace('\n\n\n\n', '\n\n')
                        st.markdown(formatted_story)
                        st.subheader("Summary")
                        st.json(result['summary'])
                        st.subheader("Actions")
                        st.json(result['actions'])
                    except Exception as e:
                        st.error(f"Simulation Error: {str(e)}")
        else:
            st.warning("Please create a universe first.")
        
    elif selection == "Timeline & History":
        st.header("Timeline & History")
        st.write("View all past days and events for your universe.")
        
        from world.timeline import TimelineManager
        timeline_mgr = TimelineManager()
        
        universes = universe_mgr.list_universes()
        if universes:
            selected_univ = st.selectbox("Select Universe to View History", universes)
            if selected_univ:
                history = timeline_mgr.load_timeline(selected_univ)
                if history:
                    st.write(f"### History of {selected_univ}")
                    # Display history in reverse chronological order (newest first)
                    for entry in reversed(history):
                        with st.expander(f"Day {entry.get('day', '?')} - {entry.get('event', 'Event')[:50]}..."):
                            st.markdown(f"**Event Summary:** {entry.get('event', 'N/A')}")
                            st.markdown(f"**Impact:** {entry.get('impact', 'N/A')}")
                            if entry.get("story"):
                                st.markdown("---")
                                st.markdown("**Full Story:**")
                                formatted_history_story = entry["story"].replace('\n', '\n\n').replace('\n\n\n\n', '\n\n')
                                st.markdown(formatted_history_story)
                else:
                    st.info("This universe has no history yet. Run the Simulation Engine to generate events!")
        else:
            st.warning("Please create a universe first.")

if __name__ == "__main__":
    main()