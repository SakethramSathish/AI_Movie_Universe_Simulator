# 🌌 AI Movie Universe Simulator

![Python](https://img.shields.io/badge/Python-3.x-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-UI-red.svg)
![Generative AI](https://img.shields.io/badge/Generative_AI-Gemma--4--31b--it-orange.svg)
![JSON](https://img.shields.io/badge/Storage-Local_JSON-green.svg)

AI Movie Universe Simulator is a dynamic platform that allows users to create living, breathing fictional universes. Powered by the Gemma LLM, the platform simulates character behaviors, relationship dynamics, and daily decisions, weaving them into a cohesive, emergent narrative over time.

## 🏗️ Architecture

The backend orchestrates multiple engines to simulate realistic character agency and narrative progression.

```mermaid
graph TD
    UI[Frontend: Streamlit App] --> |Triggers| SE(Simulation Engine)
    SE --> UM(Universe Manager)
    SE --> CM(Character Manager)
    SE --> DE(Decision Engine)
    SE --> NE(Narrative Engine)
    
    DE --> |Reads| ME(Memory Engine)
    DE --> |Reads| RE(Relationship Engine)
    
    DE --> |Generates Actions| NE
    NE --> |Weaves Story & Summary| TM(Timeline Manager)
    
    UM -.-> |Reads/Writes| LocalJSON[(Local JSON Storage)]
    CM -.-> LocalJSON
    TM -.-> LocalJSON
```

## 📂 Folder Structure

```text
├── characters/           # Character generation, memory, and relationship engines
├── docs/                 # Project documentation (PRD, TRD, API)
├── events/               # LLM prompt templates and schemas
├── exports/              # Future feature for story exports
├── frontend/             # Streamlit user interface
├── simulation/           # Core simulation, decision, and narrative orchestration
├── storage/              # Local JSON database (Universes, Characters, Timelines)
├── world/                # Universe and historical timeline management
├── .env                  # Environment variables (GEMINI_API_KEY)
└── requirements.txt      # Python dependencies
```

## 🚀 Getting Started

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Configure Environment:**
   Add your Google Gemini API Key to your `.env` file:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```
3. **Run the Application:**
   ```bash
   streamlit run frontend/app.py
   ```