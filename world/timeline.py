import json
import os
from typing import Dict, Any, List

class TimelineManager:
    """Manages the historical timeline of events for a given universe."""

    def __init__(self, storage_dir: str = "storage"):
        self.timelines_dir = os.path.join(storage_dir, "timelines")
        os.makedirs(self.timelines_dir, exist_ok=True)

    def add_event(self, universe_id: str, day: int, event_summary: str, impact: str, story: str = ""):
        """Appends a new major event to the universe's history."""
        timeline = self.load_timeline(universe_id)
        
        entry = {
            "day": day,
            "event": event_summary,
            "impact": impact,
            "story": story
        }
        
        timeline.append(entry)
        self.save_timeline(universe_id, timeline)

    def save_timeline(self, universe_id: str, timeline: List[Dict[str, Any]]):
        """Persists the timeline to storage."""
        filepath = os.path.join(self.timelines_dir, f"{universe_id}.json")
        with open(filepath, 'w') as f:
            json.dump(timeline, f, indent=4)

    def load_timeline(self, universe_id: str) -> List[Dict[str, Any]]:
        """Loads the timeline. Returns an empty list if it doesn't exist yet."""
        filepath = os.path.join(self.timelines_dir, f"{universe_id}.json")
        if not os.path.exists(filepath):
            return []
        with open(filepath, 'r') as f:
            return json.load(f)