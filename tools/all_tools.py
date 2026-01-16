# backend/tools/tools.py

from typing import List, Dict
import requests
from bs4 import BeautifulSoup
from collections import Counter
import re

from langchain.tools import tool
from langchain_text_splitters import RecursiveCharacterTextSplitter
from backend.embedding.vector_store import VectorStore

# Initialize vector store
vector_store = VectorStore()

# ----------------------------
# Tool 1: Vector Store Retrieval
# ----------------------------
@tool(response_format="content_and_artifact")
def retrieve_context(query: str):
    """
    Retrieve information from the vector store to help answer a query.
    Returns both serialized text and original Document objects.
    """
    retrieved_docs = vector_store.similarity_search(query, k=2)

    if not retrieved_docs:
        return "No relevant context found.", []

    serialized = "\n\n".join(
        f"Source: {doc.metadata}\nContent: {doc.page_content}"
        for doc in retrieved_docs
    )

    return serialized, retrieved_docs

# ----------------------------
# Tool 2: Live Web Scraper
# ----------------------------
LIVE_BLOG_URLS = [
    "https://www.mindbodygreen.com/",
    "https://nutritionfacts.org/blog/"
]

def fetch_web_content(url: str) -> str:
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        r = requests.get(url, headers=headers, timeout=15)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")
        return " ".join(soup.get_text(separator=" ", strip=True).split())
    except Exception as e:
        print(f"⚠️ Error fetching {url}: {e}")
        return ""

@tool
def scrape_live() -> Dict:
    """Fetch latest blog content from predefined URLs"""
    results: List[Dict[str, str]] = []
    for url in LIVE_BLOG_URLS:
        content = fetch_web_content(url)
        if content:
            results.append({"source": url, "content": content})

    combined_content = "\n\n".join(r["content"] for r in results)
    return {"content": combined_content, "artifact": results}

# ----------------------------
# Tool 3: Text Summarizer
# ----------------------------
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

@tool
def summarize_texts(texts: List[str], max_chunks: int = 5) -> str:
    """
    Prepare condensed context for the agent to summarize.
    Returns a string of combined chunks.
    """
    if not texts or not isinstance(texts, list):
        return "No text provided for summarization."

    combined_text = " ".join(texts).strip()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )

    chunks = splitter.split_text(combined_text)
    context = "\n\n".join(chunks[:max_chunks])

    return context

# ----------------------------
# Tool 4: Trend Detector
# ----------------------------
@tool
def extract_trends(texts: List[str], top_k: int = 5) -> Dict:
    """Extract top-k trending keywords from texts"""
    combined_text = " ".join(texts).lower()
    words = re.findall(r"\b[a-z]{3,}\b", combined_text)
    counter = Counter(words)
    most_common = counter.most_common(top_k)
    trends = [word for word, _ in most_common]

    artifact = [{"content": word, "source": "trend_detector"} for word in trends]
    return {"content": ", ".join(trends), "artifact": artifact}

# ----------------------------
# Tools list for agent registration
# ----------------------------
all_tools = [
    retrieve_context,
    scrape_live,
    summarize_texts,
    extract_trends
]
