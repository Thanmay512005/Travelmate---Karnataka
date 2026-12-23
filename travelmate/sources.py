import csv
import io
from pathlib import Path
from docx import Document
from pypdf import PdfReader

def supported_upload_types(): return ["pdf", "docx", "txt", "md", "csv"]

def _decode(data: bytes) -> str:
    for encoding in ("utf-8-sig", "utf-8", "cp1252"):
        try: return data.decode(encoding)
        except UnicodeDecodeError: continue
    return data.decode("utf-8", errors="replace")

def extract_uploaded_file(uploaded_file) -> list[dict]:
    name = Path(uploaded_file.name).name
    suffix = Path(name).suffix.lower()
    raw = uploaded_file.getvalue()
    docs = []
    if suffix == ".pdf":
        reader = PdfReader(io.BytesIO(raw))
        for page_no, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if text.strip(): docs.append({"text":text,"source":name,"location":f"page {page_no}"})
    elif suffix == ".docx":
        document = Document(io.BytesIO(raw))
        text = "\n".join(p.text.strip() for p in document.paragraphs if p.text.strip())
        if text: docs.append({"text":text,"source":name,"location":"document"})
    elif suffix == ".csv":
        rows = list(csv.reader(io.StringIO(_decode(raw))))
        text = "\n".join(" | ".join(c.strip() for c in row) for row in rows if any(c.strip() for c in row))
        if text: docs.append({"text":text,"source":name,"location":"CSV rows"})
    elif suffix in {".txt",".md"}:
        text = _decode(raw)
        if text.strip(): docs.append({"text":text,"source":name,"location":"document"})
    else: raise ValueError(f"Unsupported file type: {suffix}")
    if not docs: raise ValueError(f"No extractable text found in {name}. Scanned PDFs may need OCR.")
    return docs

def load_sample_documents(folder: Path) -> list[dict]:
    return [{"text":p.read_text(encoding="utf-8"),"source":p.name,"location":"guide"} for p in sorted(folder.glob("*.md"))]
