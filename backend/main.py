from dotenv import load_dotenv
load_dotenv()
import os
import uuid
import shutil
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, UploadFile, File, Form, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Import orchestrator graph
# from backend.orchestrator import resume_copilot_graph
from orchestrator import resume_copilot_graph
import mcp_server as mcp_server

app = FastAPI(
    title="Intelligent Resume Copilot Backend",
    # description="FastAPI service powered by LangGraph Orchestration & MCP Protocol"
)

# Enable CORS for frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create uploads directory at startup
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Data models
class AnswerItem(BaseModel):
    id: str
    question: str
    answer: str

class SubmitAnswersRequest(BaseModel):
    thread_id: str
    qa_answers: List[AnswerItem]

# Middleware helper to set OpenAI API key dynamically from header
def configure_api_keys(x_openai_key: Optional[str] = None):
    # If the user provided a key in the header, we override the environment variable
    # and re-initialize the client inside mcp_server
    key = x_openai_key or os.environ.get("OPENAI_API_KEY")
    if key:
        os.environ["OPENAI_API_KEY"] = key
        try:
            from openai import OpenAI
            mcp_server.openai_client = OpenAI(api_key=key)
            print("Successfully initialized OpenAI client using dynamic key.")
        except Exception as e:
            print(f"Error re-initializing OpenAI client: {e}")
    else:
        # Check if we have standard Gemini key
        gemini_key = os.environ.get("GEMINI_API_KEY")
        if gemini_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=gemini_key)
                mcp_server.gemini_configured = True
            except:
                pass

@app.get("/")
def read_root():
    return {
        "status": "online",
        "message": "Intelligent Resume Copilot API is running",
        "engine": "LangGraph + SQLite Memory + MCP"
    }

@app.post("/api/upload")
async def upload_resume(
    file: UploadFile = File(...),
    target_role: str = Form(...),
    preferences: str = Form(""),
    x_openai_key: Optional[str] = Header(None)
):
    # 1. Config API Key
    configure_api_keys(x_openai_key)

    # 2. Check file format
    filename = file.filename
    _, ext = os.path.splitext(filename.lower())
    if ext not in [".pdf", ".txt"]:
        raise HTTPException(status_code=400, detail="Only PDF and TXT resumes are supported.")

    # 3. Create a unique thread ID and save file
    thread_id = str(uuid.uuid4())
    temp_file_path = os.path.join(UPLOAD_DIR, f"{thread_id}{ext}")
    
    with open(temp_file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # 4. Initialize LangGraph State
    initial_state = {
        "resume_path": temp_file_path,
        "resume_text": "",
        "target_role": target_role,
        "preferences": preferences,
        "questions": [],
        "qa_answers": [],
        "ats_score": 0,
        "ats_improvements": [],
        "ats_changes": [],
        "current_skills": [],
        "missing_skills": [],
        "course_recommendations": [],
        "recommended_jobs": [],
        "current_step": "parsing"
    }

    # 5. Run the graph. It will execute Node 1 (Parsing & QA generation)
    # and then HALT (interrupt) before Node 2 due to interrupt_before=["process_answers_node"]
    config = {"configurable": {"thread_id": thread_id}}
    try:
        resume_copilot_graph.invoke(initial_state, config)
    except Exception as e:
        # Clean up temp file
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
        raise HTTPException(status_code=500, detail=f"LangGraph execution error: {str(e)}")

    # 6. Fetch current state (which contains parsed questions)
    graph_state = resume_copilot_graph.get_state(config)
    
    questions = graph_state.values.get("questions", [])
    current_step = graph_state.values.get("current_step", "waiting_for_answers")

    return {
        "thread_id": thread_id,
        "questions": questions,
        "current_step": current_step,
        "message": f"Resume parsed. Halting for Human-In-The-Loop inputs. Generated {len(questions)} questions."
    }

@app.post("/api/submit-answers")
async def submit_answers(
    req: SubmitAnswersRequest,
    x_openai_key: Optional[str] = Header(None)
):
    # 1. Config API Key
    configure_api_keys(x_openai_key)

    thread_id = req.thread_id
    answers_data = [item.dict() for item in req.qa_answers]

    config = {"configurable": {"thread_id": thread_id}}
    
    # 2. Check if state exists in SQLite DB
    graph_state = resume_copilot_graph.get_state(config)
    if not graph_state or not graph_state.values:
        raise HTTPException(status_code=404, detail="Thread state not found. Please upload the resume again.")

    # 3. Update the state with user's answers. 
    # We attribute this update to Node 1 ("parse_and_question_node") to maintain history
    resume_copilot_graph.update_state(
        config, 
        {"qa_answers": answers_data}, 
        as_node="parse_and_question_node"
    )

    # 4. Resume the graph execution by invoking with None.
    # Since the thread has a checkpoint, LangGraph picks up at process_answers_node,
    # processes answers and evaluates ATS, Skill Gap, and Job postings.
    try:
        resume_copilot_graph.invoke(None, config)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to resume LangGraph: {str(e)}")

    # 5. Fetch the final, completed state
    final_state = resume_copilot_graph.get_state(config)
    values = final_state.values

    # 6. Clean up the temp uploaded file to preserve space
    resume_path = values.get("resume_path")
    if resume_path and os.path.exists(resume_path):
        try:
            os.remove(resume_path)
        except Exception as e:
            print(f"Error deleting temporary file {resume_path}: {e}")

    # 7. Return complete analytics
    return {
        "thread_id": thread_id,
        "current_step": values.get("current_step"),
        "ats": {
            "score": values.get("ats_score", 0),
            "improvements": values.get("ats_improvements", []),
            "changes": values.get("ats_changes", [])
        },
        "skills": {
            "current_skills": values.get("current_skills", []),
            "missing_skills": values.get("missing_skills", []),
            "recommendations": values.get("course_recommendations", [])
        },
        "jobs": values.get("recommended_jobs", [])
    }

@app.get("/api/state/{thread_id}")
async def get_state(thread_id: str):
    config = {"configurable": {"thread_id": thread_id}}
    graph_state = resume_copilot_graph.get_state(config)
    
    if not graph_state or not graph_state.values:
        raise HTTPException(status_code=404, detail="Thread state not found.")

    return graph_state.values

if __name__ == "__main__":
    import uvicorn
    # Run backend on port 8000
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
