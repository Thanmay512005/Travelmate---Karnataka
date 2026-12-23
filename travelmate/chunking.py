from travelmate.config import CHUNK_OVERLAP, CHUNK_SIZE

def split_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split text into overlapping passages, preferring paragraph/sentence boundaries."""
    clean = "\n".join(line.strip() for line in text.replace("\r", "\n").split("\n"))
    clean = "\n".join(line for line in clean.splitlines() if line)
    if not clean: return []
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Require chunk_size > overlap >= 0.")
    chunks, start = [], 0
    while start < len(clean):
        end = min(start + chunk_size, len(clean))
        if end < len(clean):
            boundary = max(clean.rfind("\n", start + chunk_size // 2, end), clean.rfind(". ", start + chunk_size // 2, end))
            if boundary > start: end = boundary + 1
        piece = clean[start:end].strip()
        if piece: chunks.append(piece)
        if end >= len(clean): break
        start = max(end - overlap, start + 1)
    return chunks
