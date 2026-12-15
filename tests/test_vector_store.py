import pytest


def test_vector_store_roundtrip(tmp_path):
    pytest.importorskip("chromadb")
    from src.memory.vector_store import VectorStore
    store = VectorStore(path=str(tmp_path / "vec"))
    n = store.add("testbot", [
        "The capital of France is Paris.",
        "Water boils at 100 degrees Celsius.",
    ])
    assert n == 2
    hits = store.search("testbot", "France capital", k=1)
    assert any("Paris" in h for h in hits)
    assert store.stats("testbot") >= 2
    store.clear("testbot")
