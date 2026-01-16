# backend/main.py
import os
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
import asyncio

# ---------------- Agent imports ----------------
from agents.dynamic_agent import run_agent, is_small_talk
from agents.schemas import AgentAnswer, SourceContext

# ---------------- Load env ----------------
load_dotenv()
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")

# ---------------- FastAPI ----------------
app = FastAPI(title="Health & Wellness Agent API")

# ---------------- Request model ----------------
class QueryRequest(BaseModel):
    query: str

# ---------------- Health check ----------------
@app.get("/health")
async def health():
    return {"status": "ok"}

# ---------------- Agent endpoint ----------------
@app.post("/agent", response_model=AgentAnswer)
async def agent_endpoint(request: QueryRequest):
    query = request.query.strip()

    # ✅ Handle small talk instantly
    if is_small_talk(query):
        return AgentAnswer(
            answer="Hello 👋 How can I help you with health research or trends?",
            key_points=[],
            trends=[],
            sources=[],
        )

    # 🔹 Run agent in a background thread to prevent blocking FastAPI
    result: AgentAnswer = await asyncio.to_thread(run_agent, query)
    return result