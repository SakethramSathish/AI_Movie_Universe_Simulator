import os
import json
import google.generativeai as genai
from typing import Dict, Any, List
from events.templates import NARRATIVE_GENERATION_PROMPT, TIMELINE_SUMMARY_PROMPT

class NarrativeEngine:
    """Converts individual character actions into cohesive stories and timeline summaries."""

    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if api_key and api_key != "your_api_key_here":
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemma-4-31b-it') # Using gemma for consistent output
        else:
            self.model = None

    def generate_story_event(self, universe_state: Dict[str, Any], actions: List[str]) -> Dict[str, Any]:
        """Generates a narrative scene and a timeline summary based on character actions."""
        if not self.model:
            return {
                "story": "Time passes quietly without AI intervention.", 
                "summary": {"day": universe_state.get("current_day", 0), "event": "Nothing happened", "impact": "None"}
            }

        # Step 1: Generate the full story narrative
        story_prompt = NARRATIVE_GENERATION_PROMPT.format(
            universe_name=universe_state.get("universe_name", "Unknown"),
            genre=universe_state.get("genre", "General"),
            world_description=universe_state.get("world_description", ""),
            actions="\n".join(actions)
        )
        
        story_response = self.model.generate_content(story_prompt)
        story_scene = story_response.text.strip()

        # Step 2: Condense the story into a JSON summary for the timeline
        summary_prompt = TIMELINE_SUMMARY_PROMPT.format(
            current_day=universe_state.get("current_day", 0),
            story_scene=story_scene
        )
        
        summary_response = self.model.generate_content(summary_prompt)
        
        try:
            raw_text = summary_response.text.strip()
            
            import re
            start_tag = raw_text.rfind('<json>')
            end_tag = raw_text.rfind('</json>')
            
            if start_tag != -1 and end_tag != -1 and end_tag > start_tag:
                json_str = raw_text[start_tag+6:end_tag].strip()
            else:
                md_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', raw_text, re.DOTALL)
                if md_match:
                    json_str = md_match.group(1)
                else:
                    start_idx = raw_text.rfind('{"day"')
                    if start_idx == -1:
                        start_idx = raw_text.rfind('{ "day"')
                    if start_idx == -1:
                        start_idx = raw_text.rfind('{\n')
                    if start_idx == -1:
                        start_idx = raw_text.rfind('{')
                        
                    end_idx = raw_text.rfind('}')
                    
                    if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                        json_str = raw_text[start_idx:end_idx+1]
                    else:
                        raise Exception("Could not locate JSON block")
            
            summary_data = json.loads(json_str, strict=False)
            
        except Exception:
            # Fallback if AI fails to output valid JSON
            summary_data = {
                "day": universe_state.get("current_day", 0),
                "event": "A complex series of events occurred.",
                "impact": "Unknown implications."
            }

        return {
            "story": story_scene,
            "summary": summary_data
        }