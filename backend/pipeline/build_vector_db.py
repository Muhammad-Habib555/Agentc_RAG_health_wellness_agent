# backend/pipeline/build_vector_db.py
from backend.ingestion.ingest import ingest_all
from backend.ingestion.chunker import chunk_documents
from backend.embedding.store import VectorStore

if __name__ == "__main__":
    print("🔹 Step 1: Ingesting documents...")
    docs = ingest_all()
    print(f"Loaded {len(docs)} documents")

    print("🔹 Step 2: Chunking documents...")
    chunks = chunk_documents(docs)
    print(f"Created {len(chunks)} chunks")

    print("🔹 Step 3: Storing chunks in vector DB...")
    store = VectorStore()
    store.add_chunks(chunks)
    print(f"✅ Vector DB collection 'health_articles' created with {len(chunks)} chunks")
