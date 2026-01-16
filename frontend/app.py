# frontend/app.py
import streamlit as st
import requests
from typing import List

API_URL = "http://localhost:8000/agent"

st.set_page_config(page_title="Health & Wellness Agent", page_icon="💊")

st.title("💊 Health & Wellness Agent")
st.write("Ask about latest health trends, nutrition, and wellness research.")

query = st.text_input("Enter your question here:")

if st.button("Ask"):
    if not query.strip():
        st.warning("Please enter a question!")
    else:
        with st.spinner("Fetching answer..."):
            try:
                response = requests.post(API_URL, json={"query": query}, timeout=60)
                if response.ok:
                    data = response.json()
                    st.subheader("🧠 Agent Answer")
                    st.write(data.get("answer", ""))

                    # Optional: Trends
                    trends: List[str] = data.get("trends", [])
                    if trends:
                        st.subheader("📈 Trends Detected")
                        st.write(", ".join(trends))

                    # Optional: Sources
                    sources: List[dict] = data.get("sources", [])
                    if sources:
                        st.subheader("📚 Sources")
                        for s in sources:
                            st.markdown(f"- **{s.get('source')}**: {s.get('content')[:200]}...")
                else:
                    st.error(f"Error {response.status_code}: {response.text}")
            except requests.exceptions.RequestException as e:
                st.error(f"Request failed: {e}")
