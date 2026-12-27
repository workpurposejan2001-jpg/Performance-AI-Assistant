from pathlib import Path

from app.document_loader import chunk_text, load_document


def test_load_txt(tmp_path):
    path = tmp_path / "guide.txt"
    path.write_text("Performance testing evaluates system behavior.", encoding="utf-8")
    document = load_document(path)
    assert document.filename == "guide.txt"
    assert "Performance testing" in document.text


def test_chunk_text():
    chunks = chunk_text("abcdefghij", chunk_size=6, overlap=2)
    assert chunks
    assert all(chunks)
