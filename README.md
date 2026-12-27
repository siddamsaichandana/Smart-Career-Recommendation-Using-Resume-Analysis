<!-- Smart career recommandation using resume analysis -->

An agentic AI-powered full-stack web application designed to analyze resumes, run interactive Human-in-the-Loop (HITL) QA interviews, evaluate ATS readability, build skill-learning paths, and match candidates to premium job listings.

The application leverages **React.js** for the frontend, **FastAPI** for the backend, and **LangGraph** with a local **SQLite checkpointer** to orchestrate agent states. The design separates agents into modular tool-servers following the **Model Context Protocol (MCP)**.

---

## 🌟 Key Features

1. **Agentic Text Extraction & Parsing**: Extracts, sanitizes, and categorizes unstructured text from PDF and TXT resumes.
2. **Human-in-the-Loop (HITL) QA Agent**: Formulates up to 10 contextual doubts about structural gaps or missing details. The agent utilizes **LangGraph SQLite checkpointing** to pause execution, collect user answers via a modern UI, and resume the graph thread dynamically.
3. **The "i" Proof Button**: Next to each QA doubt, an interactive tooltip details the **exact citation / sentence** from the candidate's resume that triggered the doubt, providing absolute transparency.
4. **Dynamic ATS Evaluator**: Generates a composite score (0-100%) and provides two distinct action grids: "Things to Improve" and "Immediate Changes Needed."
5. **Skill Gap Analyzer & Courses**: Compares resume skills against target job profiles, identifies gaps, and suggests specific YouTube or Udemy learning resources with direct links.
6. **Tailored Job Matcher**: Ranks sample opportunities based on skills and preferences (e.g. Remote, Hybrid, Salary), detailing a personalized "Why you fit" vs "What you are missing" for each.
7. **Dual-Mode Intelligence**: Works out-of-the-box using a high-quality local **Heuristics NLP Engine**, and seamlessly upgrades to deep reasoning using the **OpenAI API (`gpt-4o-mini`)** or **Google Gemini API** when an API key is provided.

---

## 📐 Architecture & Protocols

```-
  ┌──────────────────────────────────────────────────────────┐
  │                    React.js Frontend                     │
  │   - App.jsx (State Controller)                           │
  │   - ResumeUpload.jsx (Drag & Drop + API Key Collector)   │
  │   - QASection.jsx (HITL QA Panel + 'i' Proof Popovers)   │
  │   - ATSAnalysis.jsx, SkillGap.jsx, JobRecommendations   │
  └────────────────────────────┬─────────────────────────────┘
                               │ HTTP REST Requests
                               ▼
  ┌──────────────────────────────────────────────────────────┐
  │                     FastAPI Backend                      │
  │   - main.py (Endpoints, Key Injection Router)            │
  └─────────────┬──────────────────────────────┬─────────────┘
                │                               │
                ▼                               ▼
  ┌───────────────────────────┐   ┌───────────────────────────┐
  │   LangGraph Orchestrator  │   │        MCP Client         │
  │ - StateGraph              │   │ - JSON-RPC Envelopes      │
  │ - SQLite Saving DB        │   │ - Discovers Tools         │
  │ - interrupt_before ["qa"] │   │ - Invokes Agent Services  │
  └─────────────┬─────────────┘   └─────────────┬─────────────┘
                │                               │
                ▼                               ▼
  ┌───────────────────────────┐   ┌───────────────────────────┐
  │    SQLite Checkpoint DB   │◄──┤        MCP Server         │
  │ - resume_checkpoints.db   │   │ - Tool Registry           │
  │ - Preserves HITL states   │   │ - Rule-based Heuristics   │
  │ - Resumes thread flow     │   │ - OpenAI / Gemini SDKs    │
  └───────────────────────────┘   └───────────────────────────┘
```

### 1. LangGraph State Machine & Checkpointing
We use a compiled `StateGraph` to manage the lifecycle of a resume review session:
- **`parse_and_question_node`**: Extracts text from the uploaded file and invokes the MCP QA tool. It updates the state with the list of questions and resume proofs.
- **Interrupt Checkpoint**: The graph is compiled with `interrupt_before=["process_answers_node"]`. When invoked, it saves state to `resume_checkpoints.db` and pauses execution.
- **Resume Flow**: When the user submits answers from the frontend, the FastAPI router calls `update_state` with the user answers, and executes `invoke(None, config)`, which triggers `process_answers_node` to execute the remaining nodes.

### 2. Model Context Protocol (MCP) Implementation
Decouples agents from orchestration:
- **MCP Server (`mcp_server.py`)**: Exposes five tool registry nodes conforming to MCP requirements. Supports `list_tools` and `call_tool`.
- **MCP Client (`mcp_client.py`)**: Models the client layer. Packages request data into standard JSON-RPC 2.0 envelopes:
  - **Request Schema**: `{"jsonrpc": "2.0", "method": "tools/call", "params": {"name": "generate_qa", "arguments": {...}}, "id": 1}`
  - **Response Schema**: `{"jsonrpc": "2.0", "result": {...}, "id": 1}`

---

## 📂 Project Directory Structure

```
resume-copilot/
├── run.bat                 # Unified Windows automation setup & launch script
├── README.md               # Full architecture & startup documentation
├── backend/
│   ├── main.py             # FastAPI REST router & dynamic API configurations
│   ├── orchestrator.py     # LangGraph workflow, checkpointers, and HITL nodes
│   ├── mcp_server.py       # MCP Server hosting five agentic tools & dual NLP engines
│   ├── mcp_client.py       # MCP JSON-RPC connection client
│   └── requirements.txt    # Python package dependencies
└── frontend/
    ├── vite.config.js      # Vite build configuration (includes backend /api proxy)
    ├── index.html          # HTML entry point (loads custom fonts)
    ├── package.json        # Node.js dependencies
    └── src/
        ├── index.css       # Premium global dark design system & styling tokens
        ├── main.jsx        # React root mounter
        ├── App.jsx         # App wrapper, progressive steps tracker & router
        └── components/
            ├── ResumeUpload.jsx       # Drag & drop upload & API key input
            ├── QASection.jsx          # HITL question list & "i" proof popovers
            ├── ATSAnalysis.jsx        # SVG circular ATS meter & revision metrics
            ├── SkillGap.jsx           # Tech pill displays & YouTube/Udemy course cards
            └── JobRecommendations.jsx # Matched job listings & dynamic fit analysis
```

---

## 🚀 Setup & Launch Instructions

### 1. Automatic One-Click Execution (Windows)
Double-click the **`run.bat`** script in the project root directory.

The script will automatically:
1. Verify Python 3.10+ and Node.js installation.
2. Build a local virtual environment (`.venv`) inside the `backend/` directory.
3. Install all required PIP and NPM dependencies.
4. Concurrently launch the FastAPI backend (Port `8000`) and the Vite React server (Port `5173`) in two separate command windows.
5. Open your default web browser to the dashboard at `http://localhost:5173/`.

---

### 2. Manual Installation

If you prefer to run setup steps manually, run the following commands:

#### A. Configure & Run Backend
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create and activate a Python virtual environment:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS/Linux:
   source .venv/bin/activate
   ```
3. Install required packages:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the FastAPI server:
   ```bash
   python main.py
   ```
   *The backend will boot up at `http://127.0.0.1:8000`.*

#### B. Configure & Run Frontend
1. Open a new terminal window and navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install node dependencies:
   ```bash
   npm install
   ```
3. Launch the Vite dev server:
   ```bash
   npm run dev
   ```
   *The React web app will boot up at `http://localhost:5173/`.*

---

## 🔒 Security & Privacy Notes

- **Dynamic API Key Protection**: If you input an OpenAI API key in the UI, it is only sent via HTTP headers (`X-OpenAI-Key`) to drive the request session, and is never logged or saved on disk.
- **Local Fallbacks**: If you do not have an API key, the app continues to operate flawlessly using specialized rules-based semantic filters that extract exact citation lines and suggest tailored jobs.
- **Local Persistence**: Thread checkpoints are stored only inside your local project workspace directory in the SQLite database `backend/resume_checkpoints.db`.
