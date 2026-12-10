from pathlib import Path

from src.indexer import HashingEmbedder, IndexStore


def test_build_search_persist_and_remove(tmp_path: Path):
    first = tmp_path / "one.txt"
    second = tmp_path / "two.txt"
    first.write_text("Python functions return values and can use annotations.", encoding="utf-8")
    second.write_text("Asyncio coroutines use await to suspend execution.", encoding="utf-8")
    store = IndexStore(tmp_path / "index", embedder=HashingEmbedder())
    stats = store.build([first, second], chunk_size=100, overlap=10)
    assert stats == {"documents": 2, "chunks": 2}
    assert store.search("coroutines await", mode="keyword")
    assert store.search("functions", mode="semantic")[0].document == "one.txt"
    loaded = IndexStore(tmp_path / "index", embedder=HashingEmbedder())
    assert loaded.load()
    assert len(loaded.chunks) == 2
    loaded.remove_document(next(doc_id for doc_id, d in loaded.documents.items() if d["name"] == "one.txt"))
    assert all(item["document"] != "one.txt" for item in loaded.chunks)


def test_empty_and_invalid_inputs(tmp_path: Path):
    store = IndexStore(tmp_path / "index", embedder=HashingEmbedder())
    assert store.search("") == []
    assert store.search("anything") == []
    empty = tmp_path / "empty.txt"
    empty.write_text("", encoding="utf-8")
    assert store.build([empty]) == {"documents": 0, "chunks": 0}
