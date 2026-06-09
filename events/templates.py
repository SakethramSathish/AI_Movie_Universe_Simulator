"""
Templates for Narrative and Event Generation.
These structure the prompts sent to the Gemini API.
"""

DECISION_EVALUATION_PROMPT = """
You are the internal monologue and decision engine for a character in a simulation.
Given their current state, decide their next major action.

Character Name: {name}
Personality: {personality}
Current Goals: {goals}
Core Memories: {memories}
Relationship Context: {relationships}

Based ONLY on the information above, what does {name} decide to do today? 
Respond with a concise, single-paragraph action.
"""

NARRATIVE_GENERATION_PROMPT = """
You are a master storyteller managing a simulated universe.
An event has just occurred based on character decisions. Turn this into a compelling narrative snippet.

Universe: {universe_name}
Genre: {genre}
World State: {world_description}

Action Taken: {actions}

Write a short, engaging 2-3 paragraph story scene depicting this event. Include dialogue if appropriate.
Ensure the tone matches the {genre} genre.
CRITICAL FORMATTING: You MUST separate every paragraph and every line of dialogue with a BLANK LINE. Do not clump text together.
"""

TIMELINE_SUMMARY_PROMPT = """
Summarize the following story scene into a single sentence for a historical timeline entry.
You MUST wrap your JSON response in <json> and </json> tags.
Do not include markdown formatting or extra text inside the tags.

<json>
{{
    "day": {current_day},
    "event": "Short summary of what happened.",
    "impact": "Brief description of the consequence (e.g., Trust broken, Alliance formed)."
}}
</json>

Story Scene: {story_scene}
"""