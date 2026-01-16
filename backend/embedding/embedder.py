# backend/embedding/embedder.py
from chromadb.utils import embedding_functions
import os

class Embedder:
    def __init__(self):
        self.fn = embedding_functions.OpenAIEmbeddingFunction(
            api_key=os.getenv("OPENAI_API_KEY"),
            model_name="text-embedding-3-large"
        )

    def embed(self, texts):
        return self.fn(texts)
