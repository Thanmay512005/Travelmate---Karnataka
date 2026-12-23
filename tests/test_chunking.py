from travelmate.chunking import split_text

def test_split_text_returns_chunks():
    text = ("Karnataka has many destinations. " * 100).strip()
    chunks = split_text(text, chunk_size=250, overlap=40)
    assert len(chunks) > 1
    assert all(chunks)

def test_split_text_empty():
    assert split_text("  \n ") == []

def test_invalid_overlap():
    try:
        split_text("hello", chunk_size=10, overlap=10)
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError")
