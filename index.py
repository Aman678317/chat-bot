from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sys
import os
from typing import List, Dict

# Add the parent directory to the path so we can import from main.py
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import create_rag_system, build_agent_graph, AgentState
from langchain_google_genai import ChatGoogleGenerativeAI

app = FastAPI(title="AutoStream AI Agent API")

# Initialize global instances so they are reused across serverless invocations
try:
    vector_store = create_rag_system()
    llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0.7)
    graph = build_agent_graph(vector_store, llm)
    agent_app = graph.compile()
except Exception as e:
    print(f"Initialization error: {e}")
    agent_app = None

class ChatRequest(BaseModel):
    user_input: str
    chat_history: List[Dict[str, str]] = []

@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    if not agent_app:
        raise HTTPException(status_code=500, detail="Agent initialization failed. Check API keys.")
        
    # Combine past messages with the new user input
    messages = request.chat_history + [{"role": "user", "content": request.user_input}]

    state = AgentState(
        messages=messages,
        user_input=request.user_input,
        intent="",
        response="",
        context="",
        lead_data={}
    )
    
    # NOTE: The current collect_lead_info_node in main.py uses input() which will block and timeout on Vercel.
    # You MUST refactor collect_lead_info_node to avoid input() before this API will fully work for lead capture.
    result = agent_app.invoke(state)
    
    return {
        "intent": result["intent"],
        "response": result["response"]
    }