# backend/retrieval/test_retriever_with_log.py

from backend.embedding.store import VectorStore

# Initialize vector store
vs = VectorStore()

# Test query
query = "Benefits of yoga for mental health"

# Log what happens during retrieval
print(f"🔹 Running test retrieval for query: '{query}'")

results = vs.collection.query(query_texts=[query], n_results=3)

num_docs = len(results["documents"][0])
print(f"✅ Retrieved {num_docs} documents from vector DB.\n")

for i, (doc, meta) in enumerate(zip(results["documents"][0], results["metadatas"][0]), 1):
    source = meta.get("source", "Unknown")
    snippet = doc[:200].replace("\n", " ")
    print(f"Document {i}:")
    print(f"   Source: {source}")
    print(f"   Snippet: {snippet}...\n")

# Additional check: see if sources match known raw data
known_sources = [
    "data/raw_articles/global_report_health.pdf",
    "data/raw_articles/who_pdf_02.pdf",
    "data/raw_articles/who3.pdf",
    "https://www.healthline.com/nutrition",
    "https://www.verywellfit.com/"
]

for i, meta in enumerate(results["metadatas"][0], 1):
    if meta["source"] in known_sources:
        print(f"✔ Document {i} confirmed from known source: {meta['source']}")
    else:
        print(f"⚠ Document {i} source NOT recognized: {meta['source']}")
