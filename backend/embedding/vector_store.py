# backend/embedding/vector_store.py

import os
from pathlib import Path
from dotenv import load_dotenv

from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

# Load OpenAI API key from environment
load_dotenv()

# Path for persistent vector DB
DB_PATH = Path("vector_db/chroma/")
DB_PATH.mkdir(parents=True, exist_ok=True)


class VectorStore:
    def __init__(self):
        # Initialize embeddings
        self.embeddings = OpenAIEmbeddings(
            model="text-embedding-3-large",
            api_key=os.getenv("OPENAI_API_KEY")
        )

        # Initialize Chroma vector store
        self.store = Chroma(
            collection_name="health_articles",  # Keep consistent
            persist_directory=str(DB_PATH),
            embedding_function=self.embeddings
        )

    def ingest_documents(self, documents):
        """
        ⚠️ Call ONLY once during initial ingestion.
        """
        return self.store.add_documents(documents)

    def similarity_search(self, query: str, k: int = 5):
        """
        ✅ Safe to call anytime at runtime — does NOT re-embed.
        """
        return self.store.similarity_search(query, k=k)


# -------------------- CLI Example --------------------
if __name__ == "__main__":
    from backend.ingestion.ingestion_pipeline import load_and_chunk_documents

    # Load & chunk documents from ingestion pipeline
    docs = load_and_chunk_documents()

    # Initialize vector store
    vs = VectorStore()

    # Ingest all documents (only call once)
    vs.ingest_documents(docs)

    print(f"✅ Ingested {len(docs)} documents into vector store")
