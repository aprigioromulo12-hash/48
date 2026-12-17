import asyncio
import ipaddress
import socket
from dataclasses import dataclass
from urllib.parse import urlparse
import httpx


@dataclass(frozen=True)
class UrlCheckResult:
    url: str
    ok: bool
    status_code: int
    reason: str


def _is_public_host(host: str) -> bool:
    try:
        infos = socket.getaddrinfo(host, None)
    except OSError:
        return False
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
            return False
    return True


async def validate_url_head(url: str, timeout_seconds: float = 4.0) -> UrlCheckResult:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return UrlCheckResult(url=url, ok=False, status_code=0, reason="URL inválida")

    if not await asyncio.to_thread(_is_public_host, parsed.hostname or ""):
        return UrlCheckResult(url=url, ok=False, status_code=0, reason="Endereço interno bloqueado")

    headers = {"User-Agent": "NoctOrchestrator/1.0 (+local-verification)"}
    try:
        async with httpx.AsyncClient(
            follow_redirects=True,
            timeout=httpx.Timeout(timeout_seconds),
            headers=headers,
        ) as client:
            resp = await client.head(url)
            if resp.status_code == 405:
                async with client.stream("GET", url) as stream_resp:
                    status = stream_resp.status_code
                    return UrlCheckResult(
                        url=str(stream_resp.url),
                        ok=200 <= status <= 399,
                        status_code=status,
                        reason="OK (GET fallback 405)" if 200 <= status <= 399 else f"HTTP {status}",
                    )
            return UrlCheckResult(
                url=str(resp.url),
                ok=200 <= resp.status_code <= 399,
                status_code=resp.status_code,
                reason="OK" if 200 <= resp.status_code <= 399 else f"HTTP {resp.status_code}",
            )
    except httpx.HTTPError as exc:
        return UrlCheckResult(url=url, ok=False, status_code=0, reason=f"Erro de rede: {exc.__class__.__name__}")
