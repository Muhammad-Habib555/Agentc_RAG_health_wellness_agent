# backend/ingestion/ingestion_pipeline.py

from pathlib import Path
import re
import requests
import pdfplumber
from bs4 import BeautifulSoup

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

# -------------------- Paths --------------------

RAW_PATH = Path("data/raw_articles/")
RAW_PATH.mkdir(parents=True, exist_ok=True)

# -------------------- URLs --------------------

STATIC_URLS = [
    "https://www.healthline.com/nutrition",
    "https://www.verywellfit.com/",
]

# -------------------- Helpers --------------------

def _clean_text(text: str) -> str:
    soup = BeautifulSoup(text, "html.parser")
    text = soup.get_text(" ", strip=True)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

# -------------------- Loaders --------------------

def load_pdfs() -> list[Document]:
    documents = []

    for pdf_file in RAW_PATH.glob("*.pdf"):
        text = ""
        with pdfplumber.open(pdf_file) as pdf:
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + " "

        cleaned = _clean_text(text)
        if cleaned:
            documents.append(
                Document(
                    page_content=cleaned,
                    metadata={"source": str(pdf_file)}
                )
            )

    return documents


def load_web(urls: list[str]) -> list[Document]:
    documents = []

    for url in urls:
        try:
            r = requests.get(
                url,
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=15
            )
            if r.ok:
                cleaned = _clean_text(r.text)
                documents.append(
                    Document(
                        page_content=cleaned,
                        metadata={"source": url}
                    )
                )
        except Exception as e:
            print(f"⚠️ Failed to fetch {url}: {e}")

    return documents

# -------------------- Pipeline --------------------

def load_and_chunk_documents() -> list[Document]:
    """
    Equivalent to:
    docs = loader.load()
    all_splits = splitter.split_documents(docs)
    """

    raw_documents = load_pdfs() + load_web(STATIC_URLS)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        add_start_index=True
    )

    return splitter.split_documents(raw_documents)

# -------------------- CLI Run --------------------

if __name__ == "__main__":
    docs = load_and_chunk_documents()
    print(f"✅ Loaded and chunked {len(docs)} documents")
