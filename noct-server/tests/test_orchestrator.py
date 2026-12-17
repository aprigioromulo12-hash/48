from pathlib import Path
import pytest
from app.cache import HybridDiskCache
from app.orchestrator import NoctOrchestrator, sanitize_turn_citations
from app.tools.local_rag import LocalRagIndex


def test_sanitize_turn_citations_removes_hallucinated_urls():
    cleaned = sanitize_turn_citations(
        "Consulte https://docs.python.org/3/ e https://fake-invented-link.example/404.",
        {"https://docs.python.org/3/"},
    )
    assert "https://docs.python.org/3/" in cleaned
    assert "https://fake-invented-link.example/404" not in cleaned


def test_cache_serves_stale_fallback_for_404(tmp_path: Path):
    cache = HybridDiskCache(cache_dir=tmp_path, ttl_seconds=0)
    cache.set("web_fetch", "https://exemplo.local/artigo", {"content": "Cache local."})
    assert cache.get("web_fetch", "https://exemplo.local/artigo", allow_stale=False) is None
    assert cache.get("web_fetch", "https://exemplo.local/artigo", allow_stale=True)["content"] == "Cache local."


def test_local_rag_retrieves_private_docs(tmp_path: Path):
    (tmp_path / "runbook.md").write_text("Porta padrão do orquestrador Noct na LAN é 8000.", encoding="utf-8")
    res = LocalRagIndex(tmp_path).search("qual a porta do orquestrador?", top_k=2)
    assert "8000" in res["results"][0]["excerpt"]


@pytest.mark.asyncio
async def test_rejects_unknown_tool_and_malformed_json(tmp_path: Path):
    orch = NoctOrchestrator(HybridDiskCache(tmp_path), LocalRagIndex(tmp_path))
    _, rec1, _ = await orch._validate_and_execute_tool(1, "shell_exec", "{}", True, True, {}, set())
    _, rec2, _ = await orch._validate_and_execute_tool(2, "web_search", "{invalid", True, True, {}, set())
    assert rec1.status == "rejected"
    assert rec2.status == "rejected"
