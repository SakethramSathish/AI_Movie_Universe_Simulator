# Technical Requirements Document (TRD)

## 1. System Architecture
UniverseForge AI is built as a local, lightweight Python application with a Streamlit-based graphical user interface. It uses a file-based JSON storage system, avoiding the need for a heavy database setup.

## 2. Technology Stack
- **Frontend**: Streamlit (`streamlit`)
- **Backend Language**: Python 3.x
- **AI Integration**: Google Generative AI SDK (`google-generativeai`)
- **LLM Model**: `gemma-4-31b-it` (used across all generative tasks for structured JSON output and narrative generation)
- **Data Storage**: Local JSON files (`json`)
- **Environment Management**: `python-dotenv` for API key handling

## 3. Data Storage Schema
Data is stored locally in the `storage/` directory, broken down into specific domains:
- `storage/universes/`: `<universe_id>.json` stores global state, day counter, and lists of character IDs.
- `storage/characters/`: `<char_id>.json` stores character traits, goals, and their personal memories.
- `storage/timelines/`: `<universe_id>.json` stores lists of historical events and impacts.
- `storage/relationships/`: `<rel_id>.json` stores trust and affinity scores between pairs of characters.

## 4. Core Modules

### 4.1 Frontend (`frontend/app.py`)
Provides the interactive UI, handling user inputs, triggering AI generation, and displaying JSON states and narratives.

### 4.2 World Management (`world/`)
- `manager.py`: Handles creation, loading, and listing of universes.
- `timeline.py`: Manages the appending and retrieval of chronological events.

### 4.3 Character Management (`characters/`)
- `generator.py`: Interfaces with the LLM to spawn characters. Implements robust `<json>` tag extraction to handle AI scratchpad hallucination.
- `memory.py`: Manages sorting and retrieving core memories for characters.
- `relationships.py`: Handles trust (0-100) and affinity (-100 to 100) dynamics between character pairs.

### 4.4 Simulation Engine (`simulation/`)
- `engine.py`: Orchestrates the daily simulation loop.
- `decision_engine.py`: Prompts the AI to generate individual character actions based on their internal state.
- `narrative_engine.py`: Prompts the AI to weave actions into a story, and then summarize the story into a timeline event.

## 5. Security & Configuration
- Requires a `GEMINI_API_KEY` stored in a local `.env` file.
- All JSON parsing implements robust fallback mechanisms and `strict=False` parsing to handle AI hallucinations and unescaped control characters.