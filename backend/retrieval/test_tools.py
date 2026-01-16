# test_all_tools.py
import os
import requests
import bs4
import re
from collections import Counter
from typing import List, Dict, Tuple

# ----------------------------
# Global tool call counter
# ----------------------------
TOOL_CALL_COUNTER: Dict[str, int] = {}

def increment_tool_counter(tool_name: str):
    TOOL_CALL_COUNTER[tool_name] = TOOL_CALL_COUNTER.get(tool_name, 0) + 1

# ----------------------------
# Embedding / Vector store mock
# ----------------------------
# Replace this with your real embedding manager if available
class EmbeddingManager:
    def similarity_search(self, query: str, top_k: int = 5) -> List[Dict[str, str]]:
        # Mock documents; replace with actual vector search
        return [{"source": "https://www.healthline.com/nutrition", "content": f"Mock content for '{query}' #{i}"} for i in range(top_k)]

embedding_manager = EmbeddingManager()

# ----------------------------
# Tools
# ----------------------------

# 1. Retrieve context from vector DB
def retrieve_context(query: str, top_k: int = 5) -> Tuple[str, List[Dict[str, str]]]:
    increment_tool_counter("retrieve_context")
    results = embedding_manager.similarity_search(query, top_k=top_k)
    combined_content = "\n\n".join(r["content"] for r in results)
    artifact = [{"source": r.get("source", "unknown"), "content": r["content"]} for r in results]
    return combined_content, artifact

# 2. Scrape live web content
LIVE_BLOG_URLS = [
    "https://www.mindbodygreen.com/",
    "https://nutritionfacts.org/blog/"
]

def fetch_web_content(url: str) -> str:
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        soup = bs4.BeautifulSoup(response.text, "html.parser")
        text = soup.get_text(separator=" ", strip=True)
        return " ".join(text.split())
    except Exception:
        return ""

def scrape_live() -> Tuple[str, List[Dict[str, str]]]:
    increment_tool_counter("scrape_live")
    results = []
    for url in LIVE_BLOG_URLS:
        text = fetch_web_content(url)
        if text:
            results.append({"source": url, "content": text})
    combined_content = "\n\n".join(r["content"] for r in results)
    return combined_content, results

# 3. Summarize texts
def summarize_texts(texts: List[str], max_chunks: int = 5) -> Tuple[str, List[Dict[str, str]]]:
    increment_tool_counter("summarizer")
    combined_text = " ".join(texts).strip()
    if not combined_text:
        return "", []
    # Simple chunking (replace with langchain text splitter if needed)
    chunks = [combined_text[i:i+500] for i in range(0, len(combined_text), 500)]
    context = "\n\n".join(chunks[:max_chunks])
    # Mock summary
    summary = "Summary of the content: " + context[:200] + "..."
    artifact = [{"source": "original_text", "content": chunk} for chunk in chunks[:max_chunks]]
    return summary, artifact

# 4. Extract trends
def extract_trends(texts: List[str], top_k: int = 5) -> Tuple[str, List[Dict[str, str]]]:
    increment_tool_counter("trend_detector")
    combined_text = " ".join(texts).lower()
    words = re.findall(r"\b[a-z]{3,}\b", combined_text)
    counter = Counter(words)
    most_common = counter.most_common(top_k)
    trends = [word for word, _ in most_common]
    artifact = [{"content": word, "source": "trend_detector"} for word in trends]
    return ", ".join(trends), artifact

# ----------------------------
# TEST SCRIPT
# ----------------------------
if __name__ == "__main__":
    query = "Benefits of yoga for mental health"

    # 1. Retrieve context
    combined_context, artifact_context = retrieve_context(query)
    print(f"\n--- retrieve_context ---\nSnippet: {combined_context[:300]}...\nArtifact: {artifact_context}\n")

    # 2. Scrape live
    combined_live, artifact_live = scrape_live()
    print(f"\n--- scrape_live ---\nSnippet: {combined_live[:300]}...\nArtifact: {artifact_live}\n")

    # 3. Summarizer
    summary, artifact_summary = summarize_texts([combined_context, combined_live])
    print(f"\n--- summarize_texts ---\nSummary: {summary[:300]}...\nArtifact: {artifact_summary}\n")

    # 4. Trend detector
    trends, artifact_trends = extract_trends([combined_context, combined_live])
    print(f"\n--- extract_trends ---\nTrends: {trends}\nArtifact: {artifact_trends}\n")

    # 5. Tool usage counts
    print("\n--- Tool usage counts ---")
    for tool_name, count in TOOL_CALL_COUNTER.items():
        print(f"{tool_name}: {count} call(s)")
