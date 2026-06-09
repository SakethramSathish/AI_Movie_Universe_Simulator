import logging
from typing import Dict, Any

from world.manager import UniverseManager
from world.timeline import TimelineManager
from characters.generator import CharacterManager
from characters.relationships import RelationshipEngine
from characters.memory import MemoryEngine
from simulation.decision_engine import DecisionEngine
from simulation.narrative_engine import NarrativeEngine

class SimulationEngine:
    """Orchestrates the entire simulation loop for a single turn."""

    def __init__(self):
        # Initialize all subsystem managers
        self.universe_mgr = UniverseManager()
        self.char_mgr = CharacterManager()
        self.timeline_mgr = TimelineManager()
        self.rel_engine = RelationshipEngine()
        self.memory_engine = MemoryEngine(self.char_mgr)
        self.decision_engine = DecisionEngine(self.char_mgr, self.memory_engine)
        self.narrative_engine = NarrativeEngine()

    def run_step(self, universe_id: str) -> Dict[str, Any]:
        """Executes one day/turn in the universe."""
        
        # 1. Load the current universe state
        universe = self.universe_mgr.load_universe(universe_id)
        universe["current_day"] += 1
        current_day = universe["current_day"]
        
        actions = []
        
        # 2. Character Decisions
        # In a massive universe, you would batch or parallelize this.
        # For MVP, we iterate through the active characters.
        for char_id in universe.get("characters", []):
            action = self.decision_engine.decide_action(char_id)
            actions.append(action)

        # 3. World Events & Story Generation
        event_data = self.narrative_engine.generate_story_event(universe, actions)
        story = event_data["story"]
        summary = event_data["summary"]

        # 4. Timeline Update
        self.timeline_mgr.add_event(
            universe_id=universe_id,
            day=current_day,
            event_summary=summary.get("event", "Unknown event"),
            impact=summary.get("impact", "No major impact"),
            story=story
        )

        # 5. Memory Updates
        # For MVP, we give all characters in the universe a memory of this major daily event.
        # In V2, we would parse the narrative to only update involved characters.
        for char_id in universe.get("characters", []):
            self.memory_engine.add_memory(
                char_id=char_id,
                event_summary=summary.get("event", ""),
                emotional_impact=summary.get("impact", ""),
                importance=3 # Default medium importance for world events
            )

        # 6. Save State
        self.universe_mgr.save_universe(universe_id, universe)

        return {
            "day": current_day,
            "actions": actions,
            "story": story,
            "summary": summary
        }