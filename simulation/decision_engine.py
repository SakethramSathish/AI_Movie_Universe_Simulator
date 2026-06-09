import os
import google.generativeai as genai
from events.templates import DECISION_EVALUATION_PROMPT

class DecisionEngine:
    """Evaluates character state to decide autonomous actions."""

    def __init__(self, character_manager, memory_engine):
        self.char_mgr = character_manager
        self.memory_engine = memory_engine
        
        api_key = os.getenv("GEMINI_API_KEY")
        if api_key and api_key != "your_api_key_here":
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemma-4-31b-it')
        else:
            self.model = None

    def decide_action(self, char_id: str) -> str:
        """Determines what a character will do this turn based on their internal state."""
        if not self.model:
            return f"Character {char_id} idles due to missing AI configuration."

        character = self.char_mgr.load_character(char_id)
        
        # Retrieve the most important memories to provide context
        memories = self.memory_engine.get_core_memories(char_id, limit=3)
        
        prompt = DECISION_EVALUATION_PROMPT.format(
            name=character.get("name", "Unknown"),
            personality=", ".join(character.get("personality", [])),
            goals=", ".join(character.get("goals", [])),
            memories=memories,
            relationships=character.get("relationships", {})
        )
        
        try:
            response = self.model.generate_content(prompt)
            return f"{character.get('name')}: {response.text.strip()}"
        except Exception as e:
            return f"{character.get('name')} hesitates. (Error: {str(e)})"