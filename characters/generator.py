import json
import os
import uuid
import google.generativeai as genai
from typing import Dict, Any

class CharacterManager:
    """Manages AI-driven character creation and local storage."""
    
    def __init__(self, storage_dir: str = "storage"):
        self.characters_dir = os.path.join(storage_dir, "characters")
        os.makedirs(self.characters_dir, exist_ok=True)
        
        # Configure Gemini API
        api_key = os.getenv("GEMINI_API_KEY")
        if api_key and api_key != "your_api_key_here":
            genai.configure(api_key=api_key)
            # Using gemma-4-31b-it for fast, structured JSON generation
            self.model = genai.GenerativeModel('gemma-4-31b-it')
        else:
            self.model = None

    def generate_character(self, universe_context: str, character_name: str = "") -> Dict[str, Any]:
        """Uses Gemini to generate a character JSON matching the target schema."""
        if not self.model:
            raise ValueError("Gemini API key is not configured. Check your .env file.")
            
        name_instruction = ""
        if character_name:
            name_instruction = f"The character's name MUST be '{character_name}'. If this name belongs to a well-known character from movies or TV shows, you MUST accurately adopt their established personality, background, traits, and goals while adapting them to fit organically into the Universe Context."
            
        prompt = f"""
        You are an AI generating a character for a fictional universe simulation.
        
        Universe Context: {universe_context}
        {name_instruction}
        
        Create a highly detailed, interesting character that fits into this world. 
        You MUST wrap your JSON response in <json> and </json> tags. 
        Do not include markdown formatting or extra text inside the tags.
        
        <json>
        {{
            "name": "{character_name if character_name else 'Full Name'}",
            "age": integer,
            "personality": ["trait1", "trait2", "trait3"],
            "background": "A 2-3 sentence backstory.",
            "goals": ["short term goal", "long term goal"],
            "strengths": ["strength1", "strength2"],
            "weaknesses": ["weakness1", "weakness2"]
        }}
        </json>
        """
        
        response = self.model.generate_content(prompt)
        
        try:
            raw_text = response.text.strip()
            
            import re
            
            # First try to find <json> tags, but use rfind to get the LAST one 
            # in case the AI mentions <json> in its reasoning
            start_tag = raw_text.rfind('<json>')
            end_tag = raw_text.rfind('</json>')
            
            if start_tag != -1 and end_tag != -1 and end_tag > start_tag:
                json_str = raw_text[start_tag+6:end_tag].strip()
            else:
                # Fallback: look for ```json ... ```
                md_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', raw_text, re.DOTALL)
                if md_match:
                    json_str = md_match.group(1)
                else:
                    # Fallback: find the last occurrence of something that looks like the start of our JSON
                    # We look for `{"name"` or `{ "name"`
                    start_idx = raw_text.rfind('{"name"')
                    if start_idx == -1:
                        start_idx = raw_text.rfind('{ "name"')
                    if start_idx == -1:
                        start_idx = raw_text.rfind('{\n')
                    if start_idx == -1:
                        start_idx = raw_text.rfind('{') # use rfind instead of find
                        
                    end_idx = raw_text.rfind('}')
                    
                    if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                        json_str = raw_text[start_idx:end_idx+1]
                    else:
                        raise Exception("Could not locate JSON block in response.")
                        
            try:
                # Use strict=False to allow unescaped newlines/control characters
                char_data = json.loads(json_str, strict=False)
            except json.JSONDecodeError as jde:
                raise Exception(f"JSON Decode Error: {str(jde)}\nExtracted JSON: {json_str}\nRaw Response: {raw_text}")
                
            # Append simulation-specific fields from TRD Schema (Section 7)
            char_data["id"] = f"char_{uuid.uuid4().hex[:8]}"
            char_data["memories"] = []
            char_data["relationships"] = {}
            
            self.save_character(char_data["id"], char_data)
            return char_data
            
        except Exception as e:
            raise Exception(f"An error occurred during generation: {str(e)}")

    def save_character(self, char_id: str, data: Dict[str, Any]):
        """Saves character state to local storage."""
        filepath = os.path.join(self.characters_dir, f"{char_id}.json")
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=4)
            
    def load_character(self, char_id: str) -> Dict[str, Any]:
        """Loads a specific character's state."""
        filepath = os.path.join(self.characters_dir, f"{char_id}.json")
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Character {char_id} not found.")
        with open(filepath, 'r') as f:
            return json.load(f)

    def delete_character(self, char_id: str):
        """Deletes a character's state from local storage."""
        filepath = os.path.join(self.characters_dir, f"{char_id}.json")
        if os.path.exists(filepath):
            os.remove(filepath)