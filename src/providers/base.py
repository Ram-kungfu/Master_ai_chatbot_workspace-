"""Abstract provider + retry/backoff."""
from __future__ import annotations
import time
from abc import ABC, abstractmethod
from typing import Dict, List
import requests


class ProviderError(Exception):
    pass


class AIProvider(ABC):
    name: str = "base"
    max_retries: int = 2
    backoff_seconds: float = 1.5
    timeout: int = 60

    def __init__(self, base_url: str, model: str, api_key: str):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = api_key

    @abstractmethod
    def _build_request(self, system_prompt: str, messages: List[Dict[str, str]]):
        ...

    @abstractmethod
    def _parse_response(self, data: Dict) -> str:
        ...

    def chat(self, system_prompt: str, messages: List[Dict[str, str]]) -> str:
        url, headers, payload = self._build_request(system_prompt, messages)
        last_err = ""
        for attempt in range(1, self.max_retries + 2):
            try:
                resp = requests.post(url, headers=headers, json=payload, timeout=self.timeout)
                if resp.status_code == 429:
                    wait = int(resp.headers.get("Retry-After", "5"))
                    last_err = f"Rate limited (429). Sleeping {wait}s."
                    time.sleep(min(wait, 30))
                    continue
                resp.raise_for_status()
                return self._parse_response(resp.json())
            except requests.exceptions.HTTPError as exc:
                body = exc.response.text[:300] if exc.response is not None else ""
                code = exc.response.status_code if exc.response is not None else 0
                last_err = f"HTTP {code}: {body}"
                if 400 <= code < 500:
                    break
            except requests.exceptions.RequestException as exc:
                last_err = f"Network error: {exc}"
            except (ValueError, KeyError, TypeError) as exc:
                last_err = f"Malformed response: {exc}"
                break
            if attempt <= self.max_retries:
                time.sleep(self.backoff_seconds * attempt)
        raise ProviderError(last_err or "Unknown provider failure.")
