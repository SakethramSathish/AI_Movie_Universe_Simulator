import os
import json
from typing import Dict, Any, List

class MemoryEngine:
    """Manages character memories to ensure persistent behavioral continuity."""

    def __init__(self, character_manager):
        self.char_mgr = character_manager

    def add_memory(self, char_id: str, event_summary: str, emotional_impact: str, importance: int):
        """
        Adds a memory to a character. 
        Importance is 1 (trivial) to 5 (life-changing).
        """
        character = self.char_mgr.load_character(char_id)
        
        memory_entry = {
            "event": event_summary,
            "impact": emotional_impact,
            "importance": importance
        }
        
        character["memories"].append(memory_entry)
        
        # Sort memories by importance so core memories are always retrieved
        character["memories"] = sorted(
            character["memories"], 
            key=lambda x: x["importance"], 
            reverse=True
        )
        
        self.char_mgr.save_character(char_id, character)

    def get_core_memories(self, char_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Retrieves the most important memories to feed into the Decision Engine."""
        character = self.char_mgr.load_character(char_id)
        return character.get("memories", [])[:limit]