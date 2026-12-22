"""Quota-aware Google Books client. A zero daily quota is not retryable."""
from __future__ import annotations
import json
import os
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

class GoogleBooksError(RuntimeError):
    pass

class GoogleBooksQuotaDisabled(GoogleBooksError):
    """Google Cloud reports a zero-valued daily project quota."""

class GoogleBooksRateLimited(GoogleBooksError):
    """Transient rate limits exceeded the bounded retry budget."""

def _quota_is_zero(payload: dict) -> bool:
    error = payload.get("error", {})
    for detail in error.get("details", []):
        metadata = detail.get("metadata", {}) if isinstance(detail, dict) else {}
        if str(metadata.get("quota_limit_value", "")) == "0":
            return True
    message = error.get("message", "")
    return "limit '0'" in message or 'limit "0"' in message

class GoogleBooksClient:
    def __init__(self, api_key: str | None = None, timeout: float = 8.0,
                 max_retries: int = 2, backoff_seconds: float = 0.4,
                 opener=urlopen, sleeper=time.sleep):
        self.api_key = api_key or os.getenv("GOOGLE_BOOKS_API_KEY")
        self.timeout = timeout
        self.max_retries = max(0, max_retries)
        self.backoff_seconds = max(0.0, backoff_seconds)
        self.opener, self.sleeper = opener, sleeper

    def search(self, query: str, max_results: int = 10) -> dict:
        if not query or not query.strip():
            raise ValueError("query must not be empty")
        if not 1 <= max_results <= 40:
            raise ValueError("max_results must be between 1 and 40")
        params = {"q": query.strip(), "maxResults": max_results}
        if self.api_key:
            params["key"] = self.api_key
        request = Request("https://www.googleapis.com/books/v1/volumes?" + urlencode(params),
                          headers={"Accept": "application/json", "User-Agent": "Aura-XLSL/1.0"})
        for attempt in range(self.max_retries + 1):
            try:
                with self.opener(request, timeout=self.timeout) as response:
                    return json.loads(response.read().decode("utf-8"))
            except HTTPError as exc:
                try:
                    payload = json.loads(exc.read().decode("utf-8", errors="replace"))
                except json.JSONDecodeError:
                    payload = {}
                if exc.code in (403, 429) and _quota_is_zero(payload):
                    raise GoogleBooksQuotaDisabled(
                        "Google Books daily quota is configured as zero. Enable or increase "
                        "books.googleapis.com daily quota in Google Cloud."
                    ) from exc
                if exc.code == 429:
                    if attempt >= self.max_retries:
                        raise GoogleBooksRateLimited(
                            "Google Books rate limit persisted after bounded retries."
                        ) from exc
                    retry_after = exc.headers.get("Retry-After") if exc.headers else None
                    try:
                        delay = float(retry_after) if retry_after else self.backoff_seconds * (2 ** attempt)
                    except ValueError:
                        delay = self.backoff_seconds * (2 ** attempt)
                    self.sleeper(min(max(delay, 0.0), 10.0))
                    continue
                raise GoogleBooksError(f"Google Books returned HTTP {exc.code}.") from exc
            except (URLError, TimeoutError) as exc:
                if attempt >= self.max_retries:
                    raise GoogleBooksError("Google Books request failed after bounded retries.") from exc
                self.sleeper(min(self.backoff_seconds * (2 ** attempt), 10.0))
        raise GoogleBooksRateLimited("Google Books retry budget exhausted.")
