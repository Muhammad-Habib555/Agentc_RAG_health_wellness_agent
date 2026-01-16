# tools_test.py
from tools.retrieve_context import retrieve_context
from tools.scrape_live import scrape_live
from tools.summarizer import summarize_texts
from tools.trend_detector import extract_trends

def test_tools():
    print("=== Testing Retrieve Context ===")
    res = retrieve_context("benefits of yoga", top_k=2)
    print("Content snippet:", res["content"][:300])
    print("Artifact:", res["artifact"], "\n")

    print("=== Testing Scrape Live ===")
    res = scrape_live()
    print("Content snippet:", res["content"][:300])
    print("Artifact:", res["artifact"], "\n")

    print("=== Testing Summarizer ===")
    sample_texts = [r["content"] for r in scrape_live()["artifact"][:3]]  # take first 3 blog contents
    res = summarize_texts(sample_texts, max_chunks=3)
    print("Summary snippet:", res["content"][:300])
    print("Artifact:", res["artifact"], "\n")

    print("=== Testing Trend Detector ===")
    res = extract_trends(sample_texts, top_k=5)
    print("Trends:", res["content"])
    print("Artifact:", res["artifact"], "\n")

if __name__ == "__main__":
    test_tools()
