import json
import os
from typing import Dict, Any, Tuple

class RelationshipEngine:
    """Manages social dynamics, trust, and affinity between characters."""

    def __init__(self, storage_dir: str = "storage"):
        self.relationships_dir = os.path.join(storage_dir, "relationships")
        os.makedirs(self.relationships_dir, exist_ok=True)

    def initialize_relationship(self, char1_id: str, char2_id: str, rel_type: str = "Neutral") -> Dict[str, Any]:
        """Sets up a baseline relationship between two characters."""
        # Generate a unique deterministic ID for the pair
        pair_id = tuple(sorted([char1_id, char2_id]))
        rel_id = f"rel_{pair_id[0]}_{pair_id[1]}"
        
        # Base stats based on Section 10 of TRD
        base_trust = 50
        base_affinity = 0
        
        if rel_type == "Family":
            base_trust, base_affinity = 80, 50
        elif rel_type == "Friend":
            base_trust, base_affinity = 70, 40
        elif rel_type == "Enemy" or rel_type == "Rivalry":
            base_trust, base_affinity = 10, -50
            
        rel_state = {
            "id": rel_id,
            "characters": [char1_id, char2_id],
            "type": rel_type,
            "trust": base_trust,          # 0 to 100
            "affinity": base_affinity,    # -100 to 100
            "history": []                 # List of event IDs that impacted them
        }
        
        self.save_relationship(rel_id, rel_state)
        return rel_state

    def update_relationship(self, rel_id: str, trust_change: int, affinity_change: int, reason: str):
        """Modifies relationship scores based on a simulation event."""
        rel_state = self.load_relationship(rel_id)
        
        # Update and clamp values
        rel_state["trust"] = max(0, min(100, rel_state["trust"] + trust_change))
        rel_state["affinity"] = max(-100, min(100, rel_state["affinity"] + affinity_change))
        rel_state["history"].append(reason)
        
        # Dynamically shift relationship type based on extreme scores
        if rel_state["affinity"] > 80 and rel_state["trust"] > 80:
            rel_state["type"] = "Ally"
        elif rel_state["affinity"] < -50 or rel_state["trust"] < 20:
            rel_state["type"] = "Enemy"
            
        self.save_relationship(rel_id, rel_state)

    def save_relationship(self, rel_id: str, state: Dict[str, Any]):
        filepath = os.path.join(self.relationships_dir, f"{rel_id}.json")
        with open(filepath, 'w') as f:
            json.dump(state, f, indent=4)

    def load_relationship(self, rel_id: str) -> Dict[str, Any]:
        filepath = os.path.join(self.relationships_dir, f"{rel_id}.json")
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Relationship {rel_id} not found.")
        with open(filepath, 'r') as f:
            return json.load(f)