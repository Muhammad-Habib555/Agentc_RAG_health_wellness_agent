import os
from dotenv import load_dotenv
from typing import List
import concurrent.futures

from langchain_openai import ChatOpenAI
from langchain.agents import create_agent

from agents.schemas import AgentAnswer, SourceContext
from agents.agent_config import get_system_prompt

# ✅ Import tools from YOUR backend
from tools.all_tools import (
    retrieve_context,
    scrape_live,
    summarize_texts,
    extract_trends,
)

# ---------------- Environment ----------------
load_dotenv()
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")

# ---------------- LLM ----------------
llm = ChatOpenAI(
    model="gpt-4.1-mini",
    temperature=0,
    timeout=20,   # 🔥 IMPORTANT
)

# ---------------- Tools ----------------
tools = [
    retrieve_context,
    scrape_live,
    summarize_texts,
    extract_trends,
]

# ---------------- Prompt ----------------
SYSTEM_PROMPT = get_system_prompt() + """

STRICT RULES:
- Always use tools for factual queries.
- NEVER answer from prior knowledge.
- If query is trivial (hi, hello), respond briefly without tools.
- Ground all answers in tool outputs only.
"""

# ---------------- Agent ----------------
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=SYSTEM_PROMPT,
)

# ---------------- Small Talk Guard ----------------
SMALL_TALK = {"hi", "hello", "hey", "thanks", "thank you"}

def is_small_talk(q: str) -> bool:
    return q.lower().strip() in SMALL_TALK

# ---------------- Agent Runner ----------------
def _run_agent(query: str):
    return agent.invoke({
        "messages": [{"role": "user", "content": query}]
    })

# ---------------- Public API ----------------
def run_agent(query: str) -> AgentAnswer:
    """
    Safe + timed execution of Agentic RAG
    """

    # ✅ Fast exit for small talk
    if is_small_talk(query):
        return AgentAnswer(
            answer="Hello 👋 How can I help you with health research or trends?",
            key_points=[],
            trends=[],
            sources=[],
        )

    try:
        # 🔥 Hard timeout (prevents hanging)
        with concurrent.futures.ThreadPoolExecutor() as executor:
            future = executor.submit(_run_agent, query)
            result = future.result(timeout=30)

        final_text = result["messages"][-1].content

        sources: List[SourceContext] = []
        trends: List[str] = []

        # 🔍 Extract artifacts safely
        for call in getattr(result, "tool_calls", []):
            artifact = call.get("artifact")

            if isinstance(artifact, list):
                for item in artifact:
                    if "source" in item and "content" in item:
                        sources.append(
                            SourceContext(
                                source=item["source"],
                                content=item["content"]
                            )
                        )
                    if call.get("name") == "extract_trends":
                        trends.append(item["content"])

        return AgentAnswer(
            answer=final_text,
            key_points=[],
            trends=list(set(trends)),
            sources=sources,
        )

    except concurrent.futures.TimeoutError:
        return AgentAnswer(
            answer="The request took too long due to live tools. Please try a more specific query.",
            key_points=[],
            trends=[],
            sources=[],
        )

    except Exception as e:
        return AgentAnswer(
            answer=f"Agent execution error: {e}",
            key_points=[],
            trends=[],
            sources=[],
        )