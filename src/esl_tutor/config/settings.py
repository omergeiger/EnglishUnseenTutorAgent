"""Configuration settings and constants for the ESL tutor."""

import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Optional

from dotenv import load_dotenv

# Load environment variables from .env file
# This file is at: src/esl_tutor/config/settings.py
# Project root is 4 levels up: settings.py -> config -> esl_tutor -> src -> root
project_root = Path(__file__).resolve().parent.parent.parent.parent
env_path = project_root / ".env"
load_dotenv(dotenv_path=env_path)

# Model configuration
MODEL_NAME = os.getenv("MODEL_NAME", "claude-sonnet-5-5")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3-coder:30b")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")

# Provider: "anthropic" or "ollama"
PROVIDERS = ("anthropic", "ollama")
_provider = "anthropic"

# Database path
DB_PATH = os.getenv("DB_PATH", "artifacts/student_models.db")

# Curriculum topic sequence
TOPIC_SEQUENCE = [
    "daily life", "family and home", "school routines",
    "food and health", "nature and environment",
    "community and citizenship", "science and discovery",
    "history and culture", "media literacy", "academic writing",
]

# LLM instances (lazy initialization)
_llm_cache: dict = {}


class ProviderSetupError(RuntimeError):
    """Raised when the selected LLM provider cannot be used (missing key, server, package)."""


def configure_provider(provider: str, ollama_model: Optional[str] = None) -> None:
    """Switch the LLM provider.

    Args:
        provider: "anthropic" or "ollama"
        ollama_model: Ollama model name override (e.g. "llama3.1:8b").
            Ignored for the anthropic provider; set MODEL_NAME to change the Claude model.
    """
    global _provider, OLLAMA_MODEL
    if provider not in PROVIDERS:
        raise ValueError(f"Unknown provider '{provider}'. Choose 'anthropic' or 'ollama'.")
    _provider = provider
    if provider == "ollama" and ollama_model:
        OLLAMA_MODEL = ollama_model
    _llm_cache.clear()


def _load_anthropic_key() -> str:
    """Return the Anthropic API key.

    Order: ANTHROPIC_API_KEY (environment or .env), then the file named by
    ESL_TUTOR_KEY_FILE (optional; the key on its first line).
    """
    key = os.getenv("ANTHROPIC_API_KEY", "").strip()
    if key and key != "your_api_key_here":
        return key
    key_file = os.getenv("ESL_TUTOR_KEY_FILE", "").strip()
    if key_file:
        path = Path(key_file).expanduser()
        try:
            key = path.read_text(encoding="utf-8").strip().splitlines()[0].strip()
        except (OSError, IndexError):
            key = ""
        if key:
            os.environ["ANTHROPIC_API_KEY"] = key
            return key
        raise ProviderSetupError(
            f"ESL_TUTOR_KEY_FILE is set but no key could be read from {path}."
        )
    raise ProviderSetupError(
        "ANTHROPIC_API_KEY not found. Set it in your .env file or environment,\n"
        "or point ESL_TUTOR_KEY_FILE at a file that holds the key.\n"
        "Get a key from: https://console.anthropic.com/settings/keys\n"
        "To run locally without a key, use --provider ollama (see README)."
    )


def _import_chat_ollama():
    try:
        from langchain_ollama import ChatOllama
    except ImportError as exc:
        raise ProviderSetupError(
            "The ollama provider needs the optional package langchain-ollama.\n"
            "Install it with: pip install -e \".[ollama]\""
        ) from exc
    return ChatOllama


def check_provider_ready() -> None:
    """Fail early, with a clear message, if the selected provider cannot run.

    anthropic: an API key must be available.
    ollama: langchain-ollama must be installed, the server must answer at
    OLLAMA_HOST, and the model must be pulled.
    """
    if _provider == "anthropic":
        _load_anthropic_key()
        return

    _import_chat_ollama()
    url = OLLAMA_HOST.rstrip("/") + "/api/tags"
    try:
        with urllib.request.urlopen(url, timeout=3) as resp:
            data = json.loads(resp.read().decode("utf-8") or "{}")
    except (urllib.error.URLError, OSError, ValueError) as exc:
        raise ProviderSetupError(
            f"Cannot reach an Ollama server at {OLLAMA_HOST} ({exc}).\n"
            "Start it with `ollama serve` (or set OLLAMA_HOST), then try again."
        ) from exc
    names = {m.get("name", "") for m in data.get("models", [])}
    if OLLAMA_MODEL not in names and f"{OLLAMA_MODEL}:latest" not in names:
        raise ProviderSetupError(
            f"Ollama model '{OLLAMA_MODEL}' is not pulled on this server.\n"
            f"Run: ollama pull {OLLAMA_MODEL}  (or pick another with --ollama-model)"
        )


def _make_llm(temperature: float, json_mode: bool) -> Any:
    if _provider == "ollama":
        ChatOllama = _import_chat_ollama()
        kwargs = {"format": "json"} if json_mode else {}
        return ChatOllama(model=OLLAMA_MODEL, temperature=temperature, base_url=OLLAMA_HOST, **kwargs)

    from langchain_anthropic import ChatAnthropic

    _load_anthropic_key()
    # Current Claude models accept only the default temperature, so it is not
    # passed here; the temperature argument applies to local models only.
    return ChatAnthropic(model=MODEL_NAME)


def get_llm(temperature: float = 0.7) -> Any:
    """Get the creative LLM instance for content generation."""
    key = f"{_provider}_llm_{temperature}"
    if key not in _llm_cache:
        _llm_cache[key] = _make_llm(temperature, json_mode=False)
    return _llm_cache[key]


def get_llm_structured(temperature: float = 0.2) -> Any:
    """Get the structured LLM instance for assessments and JSON outputs."""
    key = f"{_provider}_llm_structured_{temperature}"
    if key not in _llm_cache:
        _llm_cache[key] = _make_llm(temperature, json_mode=True)
    return _llm_cache[key]
