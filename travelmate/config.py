from pathlib import Path

APP_NAME = "TravelMate Karnataka"
DEFAULT_MODEL = "gemini-2.5-flash"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
COLLECTION_NAME = "karnataka_travel_knowledge"
ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
SAMPLE_DIR = DATA_DIR / "knowledge_base"
CHROMA_DIR = DATA_DIR / "chroma"
CHUNK_SIZE = 850
CHUNK_OVERLAP = 140
TOP_K = 5
