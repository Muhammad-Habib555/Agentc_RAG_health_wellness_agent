# backend/embedding/store.py
import chromadb
from pathlib import Path
from backend.embedding.embedder import Embedder

DB_PATH = Path("vector_db/chroma/")
DB_PATH.mkdir(parents=True, exist_ok=True)

class VectorStore:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=str(DB_PATH))
        self.embedder = Embedder()
        self.collection = self.client.get_or_create_collection(
            name="health_articles",
            embedding_function=self.embedder.fn
        )

    def add_chunks(self, chunks):
        """Add pre-chunked documents to the collection"""
        self.collection.add(
            documents=[c["content"] for c in chunks],
            metadatas=[{"source": c["source"]} for c in chunks],
            ids=[c["id"] for c in chunks]
        )

    def similarity_search(self, query: str, k: int = 5):
        """Return top-k similar documents as dicts for LangChain v1"""
        results = self.collection.query(query_texts=[query], n_results=k)
        docs = results["documents"][0]
        metadatas = results["metadatas"][0]
        return [{"page_content": d, "metadata": m} for d, m in zip(docs, metadatas)]
