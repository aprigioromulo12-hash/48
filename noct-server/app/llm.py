from typing import Any
import httpx

from app.config import settings

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"


class LLMUnavailable(Exception):
    pass


async def chat(messages: list[dict[str, Any]], tools: list[dict[str, Any]], provider: str = "auto") -> dict[str, Any]:
    order = ["ollama", "gemini"] if provider == "auto" else [provider]
    last_error: Exception | None = None

    for name in order:
        try:
            if name == "ollama":
                model = settings.ollama_model
                url = f"{settings.ollama_url.rstrip('/')}/v1/chat/completions"
                headers: dict[str, str] = {}
            else:
                if not settings.gemini_api_key:
                    raise LLMUnavailable("GEMINI_API_KEY não configurada")
                model = settings.gemini_model
                url = GEMINI_URL
                headers = {"Authorization": f"Bearer {settings.gemini_api_key}"}

            payload: dict[str, Any] = {
                "model": model,
                "messages": messages,
                "temperature": 0.15,
                "max_tokens": 1024,
            }
            if tools:
                payload["tools"] = tools
                payload["tool_choice"] = "auto"

            async with httpx.AsyncClient(timeout=settings.llm_timeout_seconds) as client:
                resp = await client.post(url, json=payload, headers=headers)
                resp.raise_for_status()
                data = resp.json()
            data["_noct_model"] = f"{name}:{model}"
            return data
        except (httpx.HTTPError, LLMUnavailable) as exc:
            last_error = exc

    raise LLMUnavailable(f"Nenhum modelo respondeu: {last_error}")
