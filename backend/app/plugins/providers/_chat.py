"""Chat-completions wire format shared by `openai_compatible` and `fake` (v1.1 06.2, 08.4). Pure functions."""

from __future__ import annotations

import json
from typing import Any

from ...contracts.f05_live import ModelRequest
from ...core.canonical_json import canonical_bytes
from ..base import ProviderError, ProviderResponse, WireRequest, WireResponse

FINISH = {"stop": "STOP", "length": "LENGTH", "content_filter": "CONTENT_FILTER"}


def chat_body(request: ModelRequest) -> bytes:
    """Model id, messages and only the parameters that are set — nothing else (no ids, hashes, correlation)."""
    body: dict[str, Any] = {"model": request.model_id,
                            "messages": [{"role": m.role, "content": m.content} for m in request.messages]}
    for k, v in sorted(request.parameters.items()):
        if v is not None and k not in body:
            body[k] = v
    return canonical_bytes(body)


def chat_wire(url: str, request: ModelRequest, headers: dict[str, str]) -> WireRequest:
    hs = {"Content-Type": "application/json", "Accept": "application/json", **headers}
    return WireRequest(url=url, headers=tuple(sorted(hs.items())), body=chat_body(request))


def _header(resp: WireResponse, name: str) -> str | None:
    return next((v for k, v in resp.headers if k.lower() == name), None)


QUOTA_MARKERS = frozenset({"insufficient_quota", "credit_balance_exhausted", "billing_hard_limit_reached"})


def parse_chat(resp: WireResponse) -> ProviderResponse | ProviderError:
    """Classify a complete HTTP response. No repair: a malformed success body is a provider error."""
    if resp.status in (401, 403):
        return ProviderError("AUTH_FAILED", False, f"HTTP {resp.status}")
    if resp.status == 429:
        try:
            err = json.loads(resp.body.decode("utf-8")).get("error", {})
            code, kind = str(err.get("code") or ""), str(err.get("type") or "")
        except (ValueError, AttributeError, UnicodeDecodeError):
            code, kind = "", ""
        if kind in QUOTA_MARKERS or code in QUOTA_MARKERS:
            # out of credit is not a rate limit: retrying cannot help (seen live: type insufficient_quota,
            # code credit_balance_exhausted)
            return ProviderError("QUOTA_EXHAUSTED", False, f"HTTP 429 {code or kind}")
        return ProviderError("RATE_LIMITED", True, f"HTTP 429 {code}".rstrip())
    if resp.status == 503 and _header(resp, "retry-after") is not None:
        return ProviderError("PROVIDER_ERROR", True, "HTTP 503 with Retry-After")
    if resp.status != 200:
        return ProviderError("PROVIDER_ERROR", False, f"HTTP {resp.status}")
    try:
        d = json.loads(resp.body.decode("utf-8"))
        choice = d["choices"][0]
        msg = choice["message"]
        refusal = msg.get("refusal")
        content = msg.get("content")
        finish = "CONTENT_FILTER" if refusal else FINISH.get(str(choice.get("finish_reason")), "UNKNOWN")
        if not refusal and not isinstance(content, str):
            return ProviderError("PROVIDER_ERROR", False, "response without message content")
        usage = d.get("usage") or {}
        u_in, u_out = usage.get("prompt_tokens"), usage.get("completion_tokens")
        model = d.get("model")
        return ProviderResponse(text=content if isinstance(content, str) else "", finish=finish,  # type: ignore[arg-type]
                                reported_model_id=model if isinstance(model, str) and model else None,
                                usage_in=u_in if isinstance(u_in, int) and u_in >= 0 else None,
                                usage_out=u_out if isinstance(u_out, int) and u_out >= 0 else None)
    except (ValueError, KeyError, IndexError, TypeError, AttributeError, UnicodeDecodeError):
        return ProviderError("PROVIDER_ERROR", False, "malformed response body")
