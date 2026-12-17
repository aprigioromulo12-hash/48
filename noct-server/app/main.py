from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.cache import HybridDiskCache
from app.config import settings
from app.llm import LLMUnavailable
from app.models import AgentRequest, AgentResponse
from app.orchestrator import NoctOrchestrator
from app.tools.local_rag import LocalRagIndex

app = FastAPI(title="48 Orchestrator", version="1.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET", "POST", "OPTIONS"], allow_headers=["*"])

cache = HybridDiskCache(cache_dir=settings.noct_cache_dir, ttl_seconds=settings.noct_cache_ttl_seconds)
rag_index = LocalRagIndex(rag_dir=settings.noct_rag_dir)
orchestrator = NoctOrchestrator(cache=cache, rag_index=rag_index)


def require_token(authorization: str = Header(default="")) -> None:
    if settings.noct_api_token and authorization != f"Bearer {settings.noct_api_token}":
        raise HTTPException(status_code=401, detail="Token inválido")


@app.get("/health")
async def health_check() -> dict[str, object]:
    return {
        "status": "ok",
        "ollama_url": settings.ollama_url,
        "ollama_model": settings.ollama_model,
        "gemini_configured": bool(settings.gemini_api_key),
        "rag_chunks": len(rag_index.chunks),
        "cache": cache.stats(),
    }


@app.post("/api/agent", response_model=AgentResponse, dependencies=[Depends(require_token)])
async def run_agent(request: AgentRequest) -> AgentResponse:
    try:
        return await orchestrator.run(request)
    except LLMUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.post("/api/rag/reindex", dependencies=[Depends(require_token)])
async def reindex_local_rag() -> dict[str, int]:
    return {"indexed_chunks": rag_index.reindex()}


@app.get("/api/cache/stats", dependencies=[Depends(require_token)])
async def get_cache_stats() -> dict[str, int]:
    return cache.stats()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host=settings.noct_api_host, port=settings.noct_api_port, reload=False)
