from langchain_openai import ChatOpenAI
from langchain.agents import create_agent

# ✅ Import ALL tools exactly as you defined them
from tools.all_tools import all_tools


def test_agent_tools():
    """
    Integration test for agent + tools:
    - Vector store retrieval
    - Live web scraping
    - Summarization
    - Trend detection
    """

    # ---------------- LLM ----------------
    model = ChatOpenAI(
        model="gpt-4.1-mini",
        temperature=0,
        timeout=20,   # 🔥 prevents hanging
    )

    # ---------------- System Prompt ----------------
    system_prompt = """
    You are a test assistant.
    Use tools to answer the user query.
    Do not answer from prior knowledge.
    Ground the final answer in tool outputs only.
    """

    # ---------------- Agent ----------------
    agent = create_agent(
        model=model,
        tools=all_tools,
        system_prompt=system_prompt,
    )

    # ---------------- Test Query ----------------
    query = (
        "What are the latest trends in nutrition and gut health "
        "based on recent articles and live health blogs?"
    )

    print("\n==============================")
    print("🔹 Running Agent Tool Test")
    print("==============================")
    print(f"\n🔹 Query: {query}\n")

    # ---------------- Run Agent (Streaming) ----------------
    for event in agent.stream(
        {"messages": [{"role": "user", "content": query}]},
        stream_mode="values",
    ):
        if "messages" in event:
            event["messages"][-1].pretty_print()


# ---------------- CLI Entry ----------------
if __name__ == "__main__":
    test_agent_tools()
