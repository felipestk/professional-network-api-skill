#!/usr/bin/env python3
"""Shared utilities for the professional-network-data skill.

This module centralizes:
- secret loading from env or key file
- RapidAPI header construction
- GET/POST request helpers
- structured JSON success/error output
- consistent exit behavior

Design goals:
- keep wrapper scripts thin
- avoid external dependencies when the stdlib is sufficient
- never print secrets
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Mapping, Optional

BASE_HOST = "professional-network-data.p.rapidapi.com"
BASE_URL = f"https://{BASE_HOST}"
DEFAULT_TIMEOUT_SECONDS = 30


class SkillError(Exception):
    """Base class for predictable skill errors."""


class ConfigError(SkillError):
    """Raised when required configuration is missing or invalid."""


class ValidationError(SkillError):
    """Raised when user input is invalid."""


class APIError(SkillError):
    """Raised when the upstream API returns an error response."""

    def __init__(self, message: str, status: Optional[int] = None, body: Any = None):
        super().__init__(message)
        self.status = status
        self.body = body


@dataclass(frozen=True)
class RequestContext:
    endpoint: str
    input_data: Dict[str, Any]


def _read_text_file(path_str: str) -> str:
    path = Path(path_str).expanduser()
    try:
        return path.read_text(encoding="utf-8").strip()
    except OSError as exc:
        raise ConfigError(f"Unable to read RAPIDAPI_KEY_FILE: {path}") from exc


def load_api_key() -> str:
    """Load the RapidAPI key from env or a file.

    Resolution order:
    1. RAPIDAPI_KEY
    2. RAPIDAPI_KEY_FILE
    3. fail clearly
    """
    direct_key = os.environ.get("RAPIDAPI_KEY", "").strip()
    if direct_key:
        return direct_key

    key_file = os.environ.get("RAPIDAPI_KEY_FILE", "").strip()
    if key_file:
        key = _read_text_file(key_file)
        if not key:
            raise ConfigError("RAPIDAPI_KEY_FILE is set but the file is empty")
        return key

    raise ConfigError(
        "Missing API key. Set RAPIDAPI_KEY or RAPIDAPI_KEY_FILE before using this skill."
    )


def build_headers() -> Dict[str, str]:
    """Construct headers for the provider.

    The API key is never logged or returned.
    """
    return {
        "Content-Type": "application/json",
        "x-rapidapi-host": BASE_HOST,
        "x-rapidapi-key": load_api_key(),
    }


def compact_json(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2, sort_keys=False)


def emit_json(data: Any, *, stream: Any = sys.stdout) -> None:
    stream.write(compact_json(data))
    stream.write("\n")
    stream.flush()


def success_payload(endpoint: str, input_data: Mapping[str, Any], data: Any) -> Dict[str, Any]:
    return {
        "ok": True,
        "endpoint": endpoint,
        "input": dict(input_data),
        "data": data,
    }


def error_payload(
    endpoint: str,
    error_type: str,
    message: str,
    *,
    status: Optional[int] = None,
    details: Any = None,
) -> Dict[str, Any]:
    payload: Dict[str, Any] = {
        "ok": False,
        "endpoint": endpoint,
        "error": {
            "type": error_type,
            "message": message,
            "status": status,
        },
    }
    if details is not None:
        payload["error"]["details"] = details
    return payload


def _parse_json_response(raw_bytes: bytes) -> Any:
    text = raw_bytes.decode("utf-8", errors="replace")
    if not text.strip():
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise APIError("Upstream response was not valid JSON") from exc


def _build_url(path: str, params: Optional[Mapping[str, Any]] = None) -> str:
    path = path if path.startswith("/") else f"/{path}"
    url = f"{BASE_URL}{path}"
    if params:
        filtered = {k: v for k, v in params.items() if v is not None}
        if filtered:
            query = urllib.parse.urlencode(filtered, doseq=True)
            url = f"{url}?{query}"
    return url


def _request(
    method: str,
    path: str,
    *,
    params: Optional[Mapping[str, Any]] = None,
    body: Optional[Mapping[str, Any]] = None,
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
) -> Any:
    url = _build_url(path, params=params)
    payload_bytes: Optional[bytes] = None
    if body is not None:
        payload_bytes = json.dumps(body).encode("utf-8")

    request = urllib.request.Request(
        url=url,
        method=method.upper(),
        data=payload_bytes,
        headers=build_headers(),
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return _parse_json_response(response.read())
    except urllib.error.HTTPError as exc:
        raw = exc.read()
        parsed_body: Any
        try:
            parsed_body = _parse_json_response(raw)
        except APIError:
            parsed_body = raw.decode("utf-8", errors="replace")
        raise APIError(
            message=f"Upstream API returned HTTP {exc.code}",
            status=exc.code,
            body=parsed_body,
        ) from exc
    except urllib.error.URLError as exc:
        raise APIError(f"Network error while calling upstream API: {exc.reason}") from exc
    except TimeoutError as exc:
        raise APIError("Request timed out while calling upstream API") from exc


def get_json(
    path: str,
    *,
    params: Optional[Mapping[str, Any]] = None,
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
) -> Any:
    return _request("GET", path, params=params, timeout=timeout)


def post_json(
    path: str,
    *,
    body: Mapping[str, Any],
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
) -> Any:
    return _request("POST", path, body=body, timeout=timeout)


def ensure_nonempty(value: Optional[str], field_name: str) -> str:
    normalized = (value or "").strip()
    if not normalized:
        raise ValidationError(f"{field_name} is required")
    return normalized


def run_endpoint(func, ctx: RequestContext) -> int:
    """Execute an endpoint wrapper and normalize error output.

    Endpoint functions should return already-normalized success payloads.
    """
    try:
        emit_json(func())
        return 0
    except ValidationError as exc:
        emit_json(
            error_payload(ctx.endpoint, "validation_error", str(exc), status=400),
            stream=sys.stderr,
        )
        return 2
    except ConfigError as exc:
        emit_json(
            error_payload(ctx.endpoint, "config_error", str(exc), status=500),
            stream=sys.stderr,
        )
        return 3
    except APIError as exc:
        emit_json(
            error_payload(
                ctx.endpoint,
                "api_error",
                str(exc),
                status=exc.status,
                details=exc.body,
            ),
            stream=sys.stderr,
        )
        return 4
    except Exception as exc:  # pragma: no cover - defensive fallback
        emit_json(
            error_payload(
                ctx.endpoint,
                "unexpected_error",
                f"Unexpected error: {exc.__class__.__name__}: {exc}",
                status=500,
            ),
            stream=sys.stderr,
        )
        return 1
