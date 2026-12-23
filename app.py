from __future__ import annotations

import os
import streamlit as st
from dotenv import load_dotenv

from travelmate.config import APP_NAME, DEFAULT_MODEL
from travelmate.ingestion import ingest_uploaded_files, ingest_sample_knowledge
from travelmate.rag import RAGEngine, answer_question
from travelmate.sources import supported_upload_types

load_dotenv()
st.set_page_config(page_title=f"{APP_NAME} | Travel Assistant", page_icon="🧭", layout="wide")

st.markdown("""
<style>
.block-container{padding-top:1.7rem;max-width:1220px}
.hero{padding:1.5rem 1.7rem;border-radius:18px;background:linear-gradient(115deg,#102b4e,#1c5790 58%,#4b8b9f);color:white;margin-bottom:1.2rem}
.hero h1{color:white;margin:0 0 .35rem}.hero p{color:#e5f0ff;margin:0}
div[data-testid="stMetric"]{background:#f6f8fb;border:1px solid #e3e9f1;padding:12px;border-radius:12px}
</style>
""", unsafe_allow_html=True)
st.markdown('<div class="hero"><h1>🧭 TravelMate Karnataka</h1><p>Your grounded Karnataka travel companion — destinations, heritage, seasons and trip planning.</p></div>', unsafe_allow_html=True)

if "engine" not in st.session_state: st.session_state.engine = None
if "chat" not in st.session_state: st.session_state.chat = []

def configured_key():
    key = os.getenv("GEMINI_API_KEY", "").strip()
    try:
        key = key or st.secrets.get("GEMINI_API_KEY", "").strip()
    except Exception:
        pass
    return key

with st.sidebar:
    st.title("TravelMate setup")
    typed_key = st.text_input("Gemini API key", type="password", placeholder="Paste your API key")
    api_key = typed_key.strip() or configured_key()
    st.success("Gemini key detected") if api_key else st.warning("Add a Gemini API key to enable answers.")
    st.divider()
    st.subheader("Knowledge base")
    if st.button("Load / refresh sample Karnataka guide", use_container_width=True):
        try:
            with st.spinner("Embedding Karnataka guide…"):
                engine = st.session_state.engine or RAGEngine()
                n = ingest_sample_knowledge(engine)
                st.session_state.engine = engine
            st.success(f"Knowledge base ready ({n} chunks processed).")
        except Exception as exc: st.error(f"Indexing failed: {exc}")
    uploads = st.file_uploader("Add travel documents", type=supported_upload_types(), accept_multiple_files=True)
    if st.button("Index uploaded documents", disabled=not uploads, use_container_width=True):
        try:
            with st.spinner("Extracting and indexing documents…"):
                engine = st.session_state.engine or RAGEngine()
                n = ingest_uploaded_files(engine, uploads)
                st.session_state.engine = engine
            st.success(f"Indexed {n} chunks.")
        except Exception as exc: st.error(f"Upload indexing failed: {exc}")
    st.divider()
    if st.button("Clear chat", use_container_width=True):
        st.session_state.chat = []
        st.rerun()

if st.session_state.engine is None:
    try:
        candidate = RAGEngine()
        if candidate.count(): st.session_state.engine = candidate
    except Exception: pass

main, side = st.columns([1.65,1], gap="large")
with main:
    st.subheader("Ask TravelMate")
    prompts = ["Plan a 3-day trip to Hampi for a first-time visitor.","What is the best season to visit Coorg?","Suggest a family-friendly 2-day trip around Mysuru.","How can I combine Badami, Aihole and Pattadakal?"]
    example = st.selectbox("Example questions", ["Choose an example…"] + prompts)
    if example != "Choose an example…" and st.button("Use example"): st.session_state.pending = example
    for item in st.session_state.chat:
        with st.chat_message(item["role"]):
            st.markdown(item["content"])
            if item.get("sources"):
                with st.expander("Retrieved sources"):
                    for src in item["sources"]: st.markdown(f"- **{src['source']}** · {src['location']}")
    question = st.session_state.pop("pending", None) or st.chat_input("Ask about Karnataka destinations, itineraries or experiences…")
    if question:
        st.session_state.chat.append({"role":"user","content":question})
        with st.chat_message("user"): st.markdown(question)
        with st.chat_message("assistant"):
            if not api_key: st.error("Add your Gemini API key in the sidebar or .env file.")
            elif st.session_state.engine is None or not st.session_state.engine.count(): st.warning("Load the sample Karnataka guide or index your own documents first.")
            else:
                try:
                    with st.spinner("Retrieving relevant passages and generating an answer…"):
                        result = answer_question(question, st.session_state.engine, api_key, st.session_state.chat[-7:-1])
                    st.markdown(result["answer"])
                    if result["sources"]:
                        with st.expander("Sources used", expanded=True):
                            for src in result["sources"]:
                                st.markdown(f"- **{src['source']}** — {src['location']} (distance: {src['distance']:.3f})")
                    st.session_state.chat.append({"role":"assistant","content":result["answer"],"sources":result["sources"]})
                except Exception as exc: st.error(f"Generation failed: {exc}")
        st.rerun()

with side:
    st.subheader("How it works")
    st.markdown("""
**1 · Ingest** — read Karnataka guides and uploaded files.

**2 · Chunk** — split documents into overlapping passages.

**3 · Embed & store** — create local embeddings and persist them in ChromaDB.

**4 · Retrieve** — find passages relevant to the question.

**5 · Generate** — Gemini answers using retrieved context and source labels.
""")
    engine = st.session_state.engine
    st.metric("Indexed chunks", engine.count() if engine else 0)
    st.metric("Answer model", DEFAULT_MODEL)
    st.info("Not a live booking, traffic, weather or opening-hours service. Verify changing details independently.")
