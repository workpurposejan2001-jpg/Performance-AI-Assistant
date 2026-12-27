"""Local LLM integration using Ollama's HTTP API."""

from dataclasses import dataclass
import logging
from typing import Optional

import requests

from app.config import OLLAMA_BASE_URL, OLLAMA_MODEL


LOGGER = logging.getLogger(__name__)


class OllamaError(RuntimeError):
    """Base error for Ollama integration."""


class OllamaConnectionError(OllamaError):
    """Raised when Ollama cannot be reached."""


class OllamaModelError(OllamaError):
    """Raised when the requested model is unavailable."""


@dataclass
class OllamaClient:
    """Small reusable client for Ollama text generation."""

    base_url: str = OLLAMA_BASE_URL
    model: str = OLLAMA_MODEL
    timeout_seconds: float = 120

    def generate(self, prompt: str, system: Optional[str] = None) -> str:
        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        payload = {"model": self.model, "prompt": prompt, "stream": False}
        if system:
            payload["system"] = system

        try:
            response = requests.post(
                f"{self.base_url}/api/generate", json=payload,
                timeout=self.timeout_seconds,
            )
        except requests.RequestException as exc:
            LOGGER.exception("Could not connect to Ollama")
            raise OllamaConnectionError(
                "Cannot connect to Ollama. Start Ollama and try again."
            ) from exc

        if response.status_code == 404:
            raise OllamaModelError(
                f"Model '{self.model}' is unavailable. "
                f"Run 'ollama pull {self.model}'."
            )
        if not response.ok:
            raise OllamaError(
                f"Ollama request failed with HTTP status {response.status_code}."
            )

        try:
            text = response.json()["response"]
        except (ValueError, KeyError) as exc:
            raise OllamaError("Ollama returned an unexpected response.") from exc
        if not isinstance(text, str):
            raise OllamaError("Ollama returned an invalid response.")
        return text.strip()

