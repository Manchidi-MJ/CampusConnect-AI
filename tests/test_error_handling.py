import json
import main


def test_valid_json(tmp_path, monkeypatch):
    p = tmp_path / "articles.json"
    p.write_text(json.dumps([{"id": "x", "title": "t", "keywords": [], "content": "c", "sources": [], "last_verified": "2026-01-01"}]))
    monkeypatch.setattr(main, "KNOWLEDGE_BASE_PATH", p)
    assert len(main.load_articles()) == 1


def test_invalid_json(tmp_path, monkeypatch):
    p = tmp_path / "articles.json"
    p.write_text("{bad")
    monkeypatch.setattr(main, "KNOWLEDGE_BASE_PATH", p)
    import pytest
    with pytest.raises(RuntimeError):
        main.load_articles()


def test_not_list(tmp_path, monkeypatch):
    p = tmp_path / "articles.json"
    p.write_text(json.dumps({"a": 1}))
    monkeypatch.setattr(main, "KNOWLEDGE_BASE_PATH", p)
    import pytest
    with pytest.raises(RuntimeError):
        main.load_articles()


def test_malformed_retrieval(tmp_path, monkeypatch):
    p = tmp_path / "articles.json"
    p.write_text(json.dumps([123, None, {"id": "x"}]))
    monkeypatch.setattr(main, "KNOWLEDGE_BASE_PATH", p)
    assert main.retrieve_articles("anything") == []
