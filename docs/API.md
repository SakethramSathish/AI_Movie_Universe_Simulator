# Internal API Documentation

This document outlines the primary classes and methods used internally by the UniverseForge AI backend.

## 1. `world.manager.UniverseManager`
Manages the global state of simulation universes.

- `__init__(storage_dir="storage")`: Initializes storage directories.
- `create_universe(name: str, genre: str, description: str) -> Dict`: Creates a new universe JSON and returns its state.
- `load_universe(universe_id: str) -> Dict`: Retrieves universe state.
- `save_universe(universe_id: str, state: Dict)`: Persists universe state to disk.
- `list_universes() -> List[str]`: Returns a list of all existing universe IDs.

## 2. `characters.generator.CharacterManager`
Handles AI-driven character generation and storage.

- `generate_character(universe_context: str, character_name: str = "") -> Dict`: Prompts the AI to create a character fitting the context. Supports requesting specific named characters and adopting their established lore.
- `save_character(char_id: str, data: Dict)`: Saves character data.
- `load_character(char_id: str) -> Dict`: Retrieves character data.
- `delete_character(char_id: str)`: Permanently deletes a character's JSON file.

## 3. `simulation.engine.SimulationEngine`
The central orchestrator for advancing time.

- `run_step(universe_id: str) -> Dict`: Executes a single day/turn. Gathers character decisions, weaves them into a narrative, updates timelines, and adds memories. Returns a dictionary containing the generated `story`, `summary`, and character `actions`.

## 4. `simulation.decision_engine.DecisionEngine`
Determines character actions based on their psychology.

- `__init__(character_manager, memory_engine)`: Injects dependencies.
- `decide_action(char_id: str) -> str`: Evaluates a character's traits, goals, and core memories to output a single-paragraph action for the day.

## 5. `simulation.narrative_engine.NarrativeEngine`
Weaves individual actions into global stories.

- `generate_story_event(universe_state: Dict, actions: List[str]) -> Dict`: Takes a list of character actions and the universe context to generate a multi-paragraph narrative scene. It then summarizes this scene into a structured timeline event. Returns `{"story": "...", "summary": {...}}`.

## 6. `world.timeline.TimelineManager`
Manages historical event logs.

- `add_event(universe_id: str, day: int, event_summary: str, impact: str)`: Appends a new event to the universe's timeline.
- `load_timeline(universe_id: str) -> List[Dict]`: Retrieves the chronological history.

## 7. `characters.memory.MemoryEngine`
Handles cognitive persistence.

- `add_memory(char_id: str, event_summary: str, emotional_impact: str, importance: int)`: Adds a memory and sorts the character's memory array by importance.
- `get_core_memories(char_id: str, limit: int = 5) -> List[Dict]`: Retrieves the top `limit` most important memories for decision making.

## 8. `characters.relationships.RelationshipEngine`
Handles social dynamics.

- `initialize_relationship(char1_id: str, char2_id: str, rel_type: str) -> Dict`: Sets up a baseline relationship pair with starting trust and affinity.
- `update_relationship(rel_id: str, trust_change: int, affinity_change: int, reason: str)`: Modifies scores dynamically and shifts relationship types (e.g., Friend to Enemy) based on thresholds.