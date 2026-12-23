# 🧭 TravelMate Karnataka — RAG Travel Assistant

A Karnataka-focused Generative AI travel assistant built with **Retrieval-Augmented Generation (RAG)**. It retrieves relevant passages from a local Karnataka travel knowledge base using **Sentence Transformers + ChromaDB**, then uses **Google Gemini** to generate grounded answers with source references.

> Educational portfolio prototype. It does not provide live traffic, bookings, weather, schedules, prices or opening hours. Verify time-sensitive details with official sources.

## Features
- Karnataka starter knowledge covering Mysuru, Hampi, Coorg, Chikkamagaluru, Gokarna, Badami–Aihole–Pattadakal, Bengaluru, Jog Falls, Udupi, Belur and Halebidu.
- Upload PDF, DOCX, TXT, Markdown and CSV documents.
- Text extraction, overlapping chunking and source metadata.
- Local embeddings using Sentence Transformers (all-MiniLM-L6-v2).
- Persistent ChromaDB vector storage and semantic retrieval.
- Gemini answer generation constrained to retrieved context.
- Inline source markers and visible retrieved-source list.
- Streamlit chat UI and secure API-key configuration.
- No Docker required.

## Architecture
```text
Documents → Extract text → Chunk → Sentence Transformer embeddings
          → Persistent ChromaDB

Question → Query embedding → ChromaDB similarity search
         → Top-k passages + metadata → Grounded Gemini prompt
         → Answer with source markers → Streamlit UI
```

## Tech stack
| Component | Technology |
|---|---|
| UI | Streamlit |
| LLM | Google Gemini (gemini-2.5-flash) |
| Embeddings | Sentence Transformers |
| Vector database | ChromaDB |
| PDF / DOCX | pypdf / python-docx |
| Config | python-dotenv |
| Language | Python 3.10–3.12 recommended |

## Installation (Windows)
1. Install Python 3.10, 3.11 or 3.12. Enable **Add Python to PATH**.
2. Clone:
```powershell
git clone https://github.com/Thanmay512005/Travelmate---Karnataka.git
cd Travelmate---Karnataka
```
3. Create and activate a virtual environment:
```powershell
python -m venv .venv
.venv\Scripts\activate
```
If PowerShell blocks activation:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```
4. Install dependencies:
```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```
The first run downloads the embedding model and may take a few minutes.

## Gemini API key
1. Visit [Google AI Studio](https://aistudio.google.com/).
2. Sign in and create an API key from the API key section.
3. In the project root, create a file named `.env`:
```env
GEMINI_API_KEY=your_actual_api_key_here
```
4. Save it. Never commit or share this key. The `.env` file is ignored by Git.

Alternatively, paste the key into the app's sidebar. You can also create `.streamlit/secrets.toml`:
```toml
GEMINI_API_KEY = "your_actual_api_key_here"
```
Do not commit secrets.

## Run
With the virtual environment active:
```powershell
streamlit run app.py
```
Open http://localhost:8501.

## First-time usage
1. Configure the Gemini API key.
2. Click **Load / refresh sample Karnataka guide** in the sidebar.
3. Ask a question, for example:
   - Plan a 3-day heritage trip to Hampi.
   - What can I see in Mysuru in one day?
   - Compare Coorg and Chikkamagaluru for a nature trip.
   - How can I plan a Badami, Aihole and Pattadakal circuit?
4. Expand **Sources used** to inspect retrieved source files.
5. Upload your own travel documents and click **Index uploaded documents**.

The persistent vector index is stored locally in `data/chroma/`. Delete this folder only if you want to rebuild the index.

## RAG pipeline
1. Ingest built-in Markdown guides and user-uploaded documents.
2. Extract text from supported formats. Scanned PDFs without a text layer need OCR first.
3. Split text into overlapping chunks and retain source metadata.
4. Embed chunks locally with Sentence Transformers.
5. Store vectors, text and metadata in ChromaDB.
6. Embed the user's question and retrieve the closest passages by cosine distance.
7. Build a grounding prompt with retrieved passages and source labels.
8. Generate an answer with Gemini and display source references.

## Security and privacy
- Never commit `.env`, `.streamlit/secrets.toml`, or API keys.
- If a key is exposed, revoke it in Google AI Studio and create a replacement.
- Uploaded text is stored locally in the ChromaDB folder.
- The question and retrieved context are sent to Gemini for answer generation. Do not upload confidential material unless you are authorized to share it.
- This prototype does not implement user accounts, access control, encryption-at-rest or multi-user isolation.

## Troubleshooting
| Issue | Fix |
|---|---|
| Python not recognized | Reinstall Python and enable PATH, or use `py`. |
| Streamlit not recognized | Activate `.venv` and run `python -m pip install -r requirements.txt`. |
| Gemini key error | Check key, API access and quota in Google AI Studio. |
| Model download slow | First run downloads the embedding model; keep terminal open. |
| PDF has no text | It may be scanned; OCR it and upload a searchable PDF. |
| Chroma/index error | Stop app, back up then remove `data/chroma/`, and re-index. |
| Weak answer | Add a more relevant document or ask a narrower question. |

## Project structure
```text
Travelmate---Karnataka/
├── app.py
├── travelmate/
│   ├── __init__.py
│   ├── config.py
│   ├── sources.py
│   ├── chunking.py
│   ├── ingestion.py
│   └── rag.py
├── data/knowledge_base/
│   ├── karnataka_destinations.md
│   ├── itinerary_planning.md
│   └── food_and_culture.md
├── tests/test_chunking.py
├── .streamlit/config.toml
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Limitations and future work
The included guides are starter content, not an exhaustive authoritative travel database. Live web grounding, OCR, multilingual Kannada retrieval, reranking, automated RAG evaluation, source URL tracking, authentication and multi-user isolation are potential extensions.

## Portfolio description
Built a Karnataka-focused Generative AI travel assistant using Python and Streamlit. Implemented document ingestion, overlapping text chunking, Sentence Transformers embeddings, persistent ChromaDB vector search and Gemini-based grounded response generation with source references. Added user document uploads and secure API-key configuration.

## License
MIT. See [LICENSE](LICENSE).
