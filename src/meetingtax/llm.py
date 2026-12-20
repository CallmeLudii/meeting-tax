"""LLM providers. Only two for now: a local Ollama server and a mock for tests.

No paid API is called anywhere in this file.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Callable, Protocol


class ProviderError(RuntimeError):
    pass


class Provider(Protocol):
    name: str

    def complete(self, system: str, user: str) -> str: ...


class MockProvider:
    """Returns a prepared answer. Used in tests and for the demo fixtures."""

    name = "mock"

    def __init__(self, answer: str | Callable[[str, str], str]):
        self._answer = answer
        self.calls: list[tuple[str, str]] = []

    def complete(self, system: str, user: str) -> str:
        self.calls.append((system, user))
        if callable(self._answer):
            return self._answer(system, user)
        return self._answer


class OllamaProvider:
    """Local model through Ollama's HTTP API (default http://127.0.0.1:11434)."""

    name = "ollama"

    def __init__(self, model: str, host: str = "http://127.0.0.1:11434", timeout: int = 300):
        self.model = model
        self.host = host.rstrip("/")
        self.timeout = timeout

    def complete(self, system: str, user: str) -> str:
        body = json.dumps(
            {
                "model": self.model,
                "stream": False,
                "format": "json",
                "options": {"temperature": 0},
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            f"{self.host}/api/chat", data=body, headers={"Content-Type": "application/json"}
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                data = json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:300]
            raise ProviderError(f"Ollama answered {e.code}: {detail}") from e
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            raise ProviderError(
                f"Could not reach Ollama at {self.host}. Is it running and is the model "
                f"'{self.model}' pulled? ({e})"
            ) from e
        try:
            return data["message"]["content"]
        except (KeyError, TypeError) as e:
            raise ProviderError(f"Unexpected Ollama answer: {str(data)[:200]}") from e
