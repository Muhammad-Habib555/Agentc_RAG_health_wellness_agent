Health & Wellness Knowledge Ingestion System (RAG Agent)

This project is a Retrieval-Augmented Generation (RAG) system that collects, processes, and manages health-related knowledge from multiple sources, including PDFs, websites, and blogs. The system automatically updates when source content changes, making it suitable for dynamic, production-level AI pipelines.

The frontend is built with Streamlit, and the backend is built with FastAPI.

Features

Multi-source ingestion: Fetches health content from WHO, blogs, PDFs, and offline documents

Text processing: Cleans HTML, ads, special characters, and splits large documents into chunks

RAG pipeline: Creates vector embeddings and stores them in a local vector database for fast retrieval

Auto-update tools: Monitors sources for changes and automatically updates the knowledge base

Full-stack integration: Frontend (Streamlit) communicates with backend (FastAPI)

Extensible & modular: Easy to add new sources, PDFs, or tools

Requirements

Before running the project, install all required dependencies:

pip install -r requirements.txt


Make sure you are using Python 3.10+ and a virtual environment.

How to Run the Project (Step-by-Step)

Follow this order carefully:

Install dependencies

`pip install -r requirements.txt`


Run the Backend (FastAPI)

`uvicorn app.backend.main:app --reload`


This starts the backend server with live reload.

Run the Frontend (Streamlit)

`treamlit run app.frontend.app.py`


This launches the frontend and connects to the backend automatically.