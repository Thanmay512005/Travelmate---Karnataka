from google import genai
from google.genai import types
import chromadb
from sentence_transformers import SentenceTransformer
from travelmate.config import CHROMA_DIR, COLLECTION_NAME, DEFAULT_MODEL, EMBEDDING_MODEL, TOP_K

class RAGEngine:
    def __init__(self):
        CHROMA_DIR.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=str(CHROMA_DIR))
        self.collection = self.client.get_or_create_collection(name=COLLECTION_NAME, metadata={"hnsw:space":"cosine"})
        self.embedder = SentenceTransformer(EMBEDDING_MODEL)

    def count(self): return self.collection.count()

    def add(self, texts, metadatas, ids):
        embeddings = self.embedder.encode(texts, normalize_embeddings=True).tolist()
        existing = set()
        for offset in range(0, len(ids), 400):
            result = self.collection.get(ids=ids[offset:offset+400], include=[])
            existing.update(result.get("ids", []))
        rows = [(t,m,i,e) for t,m,i,e in zip(texts,metadatas,ids,embeddings) if i not in existing]
        if rows:
            self.collection.add(documents=[r[0] for r in rows], metadatas=[r[1] for r in rows],
                                ids=[r[2] for r in rows], embeddings=[r[3] for r in rows])

    def retrieve(self, query, top_k=TOP_K):
        if not self.count(): return []
        vector = self.embedder.encode([query], normalize_embeddings=True).tolist()
        result = self.collection.query(query_embeddings=vector, n_results=min(top_k,self.count()),
                                       include=["documents","metadatas","distances"])
        return [{"text":d,**(m or {}),"distance":float(dist)} for d,m,dist in
                zip(result["documents"][0],result["metadatas"][0],result["distances"][0])]

def answer_question(question, engine, api_key, history=None):
    hits = engine.retrieve(question)
    if not hits:
        return {"answer":"I couldn't find relevant information in the indexed Karnataka travel documents. Add a relevant guide or ask a narrower question.","sources":[]}
    context = "\n\n".join(
        f"[SOURCE {i}] File: {h.get('source','Unknown')}; Location: {h.get('location','Unknown')}; Chunk: {h.get('chunk','?')}\n{h['text']}"
        for i,h in enumerate(hits,1))
    history_text = "\n".join(f"{m['role'].upper()}: {m['content']}" for m in (history or [])[-6:])
    prompt = f"""You are TravelMate Karnataka, a careful travel assistant focused on Karnataka, India.
Answer using ONLY the retrieved context below.
- Do not invent facts, prices, opening hours, schedules, travel durations, permits or availability.
- If context is insufficient, say what is missing.
- Keep the answer practical and structured.
- Cite factual claims inline as [1], [2], matching source numbers.
- Never claim information is live or recently verified.
- Chat history is only for resolving follow-up references, not factual evidence.

Conversation context:
{history_text or 'None'}

Retrieved context:
{context}

User question:
{question}

Answer with inline source markers and briefly flag important details not verified by the knowledge base."""
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(model=DEFAULT_MODEL, contents=prompt,
        config=types.GenerateContentConfig(temperature=0.25,max_output_tokens=1200))
    answer = (response.text or "").strip() or "Gemini returned an empty response. Please try again."
    sources, seen = [], set()
    for h in hits:
        key = (h.get("source"),h.get("location"),h.get("chunk"))
        if key not in seen:
            seen.add(key); sources.append({"source":h.get("source","Unknown"),"location":h.get("location","Unknown"),
                                           "chunk":h.get("chunk","?"),"distance":h["distance"]})
    return {"answer":answer,"sources":sources}
