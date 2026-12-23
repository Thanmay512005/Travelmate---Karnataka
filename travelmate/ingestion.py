import hashlib
from travelmate.chunking import split_text
from travelmate.config import SAMPLE_DIR
from travelmate.sources import extract_uploaded_file, load_sample_documents

def _stable_id(source, location, chunk):
    return hashlib.sha256(f"{source}|{location}|{chunk}".encode("utf-8")).hexdigest()

def add_documents(engine, documents: list[dict]) -> int:
    texts, metadatas, ids = [], [], []
    for doc in documents:
        for index, chunk in enumerate(split_text(doc["text"])):
            texts.append(chunk)
            metadatas.append({"source":doc["source"],"location":doc.get("location","unknown"),"chunk":index+1})
            ids.append(_stable_id(doc["source"],doc.get("location","unknown"),chunk))
    if texts: engine.add(texts, metadatas, ids)
    return len(texts)

def ingest_sample_knowledge(engine):
    docs = load_sample_documents(SAMPLE_DIR)
    if not docs: raise ValueError("No sample Markdown guides found.")
    return add_documents(engine, docs)

def ingest_uploaded_files(engine, uploaded_files):
    docs = []
    for uploaded in uploaded_files: docs.extend(extract_uploaded_file(uploaded))
    return add_documents(engine, docs)
