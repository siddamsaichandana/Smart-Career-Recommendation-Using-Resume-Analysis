import os
from typing import Dict, List, Any, TypedDict, Optional
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.sqlite import SqliteSaver
from mcp_client import MCPClient

# Define the State shape for the LangGraph
class GraphState(TypedDict):
    resume_path: str
    resume_text: str
    target_role: str
    preferences: str
    questions: List[Dict[str, Any]]
    qa_answers: List[Dict[str, Any]]
    ats_score: int
    ats_improvements: List[str]
    ats_changes: List[str]
    current_skills: List[str]
    missing_skills: List[str]
    course_recommendations: List[Dict[str, Any]]
    recommended_jobs: List[Dict[str, Any]]
    current_step: str

# Instantiate the MCP Client
mcp_client = MCPClient()

# Node 1: Extract Text & Generate Questions (QA Agent)
def parse_and_question_node(state: GraphState) -> Dict[str, Any]:
    print("--- [Node: Parser & QA Generator] ---")
    
    # 1. Parse Resume using Parser Tool
    parse_result = mcp_client.execute_tool(
        "parse_resume", 
        {"file_path": state["resume_path"]}
    )
    
    if "error" in parse_result:
        # Fallback raw string if parsing fails
        resume_text = "Empty Resume Content. Unable to extract text."
    else:
        resume_text = parse_result.get("text", "")

    # 2. Formulate QA questions using QA Tool
    qa_result = mcp_client.execute_tool(
        "generate_qa", 
        {
            "resume_text": resume_text,
            "target_role": state["target_role"]
        }
    )
    
    questions = qa_result.get("questions", [])
    
    return {
        "resume_text": resume_text,
        "questions": questions,
        "current_step": "waiting_for_answers"
    }

# Node 2: Analyze Resume (ATS, Skill Gap, Job Matching Agents)
def process_answers_node(state: GraphState) -> Dict[str, Any]:
    print("--- [Node: Resume Analyzer Engine] ---")
    
    resume_text = state["resume_text"]
    target_role = state["target_role"]
    qa_answers = state.get("qa_answers", [])
    preferences = state.get("preferences", "")

    # 1. Evaluate ATS score
    ats_result = mcp_client.execute_tool(
        "evaluate_ats",
        {
            "resume_text": resume_text,
            "target_role": target_role,
            "qa_answers": qa_answers
        }
    )
    
    # 2. Analyze Skill Gap & Courses
    skills_result = mcp_client.execute_tool(
        "analyze_skill_gap",
        {
            "resume_text": resume_text,
            "target_role": target_role
        }
    )
    
    # 3. Recommend Jobs
    jobs_result = mcp_client.execute_tool(
        "recommend_jobs",
        {
            "resume_text": resume_text,
            "target_role": target_role,
            "preferences": preferences
        }
    )

    return {
        "ats_score": ats_result.get("score", 70),
        "ats_improvements": ats_result.get("improvements", []),
        "ats_changes": ats_result.get("changes", []),
        "current_skills": skills_result.get("current_skills", []),
        "missing_skills": skills_result.get("missing_skills", []),
        "course_recommendations": skills_result.get("recommendations", []),
        "recommended_jobs": jobs_result.get("recommendations", []),
        "current_step": "completed"
    }

# Create and configure the state graph
workflow = StateGraph(GraphState)

# Add our nodes to the graph
workflow.add_node("parse_and_question_node", parse_and_question_node)
workflow.add_node("process_answers_node", process_answers_node)

# Connect edges
workflow.set_entry_point("parse_and_question_node")
workflow.add_edge("parse_and_question_node", "process_answers_node")
workflow.add_edge("process_answers_node", END)

# Set up SQLite checkpointer for memory persistence
db_path = "resume_checkpoints.db"
# SqliteSaver.from_conn_string returns a context manager in recent versions of langgraph.
# We manually extract the checkpointer instance by entering its context.
checkpointer_cm = SqliteSaver.from_conn_string(db_path)
checkpointer = checkpointer_cm.__enter__()

# Compile graph with human-in-the-loop interrupt BEFORE processing the QA answers
# This freezes graph execution after QA generation so the user can submit answers.
resume_copilot_graph = workflow.compile(
    checkpointer=checkpointer,
    interrupt_before=["process_answers_node"]
)
