import json
import os
from typing import Dict, Any, List

class UniverseManager:
    """Manages the creation, persistence, and state of simulated universes."""
    
    def __init__(self, storage_dir: str = "storage"):
        self.storage_dir = storage_dir
        self.universes_dir = os.path.join(storage_dir, "universes")
        self._ensure_directories()

    def _ensure_directories(self):
        """Creates standard storage directories if they do not exist."""
        os.makedirs(self.universes_dir, exist_ok=True)
        os.makedirs(os.path.join(self.storage_dir, "characters"), exist_ok=True)
        os.makedirs(os.path.join(self.storage_dir, "relationships"), exist_ok=True)
        os.makedirs(os.path.join(self.storage_dir, "timelines"), exist_ok=True)

    def create_universe(self, name: str, genre: str, description: str) -> Dict[str, Any]:
        """Initializes a new universe based on the TRD schema."""
        universe_id = name.lower().replace(" ", "_")
        
        universe_state = {
            "id": universe_id,
            "universe_name": name,
            "genre": genre,
            "world_description": description,
            "current_day": 0,
            "status": "active",
            "characters": [],      # List of character IDs
            "relationships": {},   # Relationship mapping graph reference
            "events": [],          # List of recent event IDs
            "timeline": []         # Core timeline summary
        }
        
        self.save_universe(universe_id, universe_state)
        return universe_state

    def save_universe(self, universe_id: str, state: Dict[str, Any]):
        """Writes the universe state to a local JSON file."""
        filepath = os.path.join(self.universes_dir, f"{universe_id}.json")
        with open(filepath, 'w') as f:
            json.dump(state, f, indent=4)

    def load_universe(self, universe_id: str) -> Dict[str, Any]:
        """Loads a universe state from storage."""
        filepath = os.path.join(self.universes_dir, f"{universe_id}.json")
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Universe {universe_id} not found.")
        with open(filepath, 'r') as f:
            return json.load(f)

    def list_universes(self) -> List[str]:
        """Returns a list of all saved universe IDs."""
        if not os.path.exists(self.universes_dir):
            return []
        return [f.replace(".json", "") for f in os.listdir(self.universes_dir) if f.endswith(".json")]