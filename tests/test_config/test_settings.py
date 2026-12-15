"""Tests for provider configuration (no network, no API key needed)."""

import pytest

from esl_tutor.config import settings


@pytest.fixture(autouse=True)
def reset_provider(monkeypatch):
    monkeypatch.setattr(settings, "_provider", "anthropic")
    monkeypatch.setattr(settings, "OLLAMA_MODEL", "qwen3-coder:30b")
    monkeypatch.setattr(settings, "MODEL_NAME", "claude-test-model")
    yield
    settings._llm_cache.clear()


class TestConfigureProvider:
    def test_ollama_model_ignored_for_anthropic(self):
        settings.configure_provider("anthropic", ollama_model="llama3.1:8b")
        assert settings.MODEL_NAME == "claude-test-model"
        assert settings.OLLAMA_MODEL == "qwen3-coder:30b"

    def test_ollama_model_applied_for_ollama(self):
        settings.configure_provider("ollama", ollama_model="llama3.1:8b")
        assert settings._provider == "ollama"
        assert settings.OLLAMA_MODEL == "llama3.1:8b"
        assert settings.MODEL_NAME == "claude-test-model"

    def test_unknown_provider_rejected(self):
        with pytest.raises(ValueError):
            settings.configure_provider("openai")


class TestProviderReady:
    def test_missing_key_gives_clear_error(self, monkeypatch):
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        monkeypatch.delenv("ESL_TUTOR_KEY_FILE", raising=False)
        with pytest.raises(settings.ProviderSetupError, match="ANTHROPIC_API_KEY not found"):
            settings.check_provider_ready()

    def test_key_file_is_used(self, monkeypatch, tmp_path):
        key_file = tmp_path / "key.txt"
        key_file.write_text("test-key-value\n")
        monkeypatch.setenv("ANTHROPIC_API_KEY", "")  # restored after the test
        monkeypatch.setenv("ESL_TUTOR_KEY_FILE", str(key_file))
        settings.check_provider_ready()
        import os
        assert os.environ["ANTHROPIC_API_KEY"] == "test-key-value"

    def test_unreachable_ollama_gives_clear_error(self, monkeypatch):
        pytest.importorskip("langchain_ollama")
        monkeypatch.setattr(settings, "OLLAMA_HOST", "http://127.0.0.1:9")
        settings.configure_provider("ollama")
        with pytest.raises(settings.ProviderSetupError, match="Cannot reach an Ollama server"):
            settings.check_provider_ready()


def test_anthropic_llm_sends_no_temperature(monkeypatch):
    """Claude models reject non-default temperature values."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    settings.configure_provider("anthropic")
    llm = settings._make_llm(0.2, json_mode=True)
    assert getattr(llm, "temperature", None) is None


def test_message_text_handles_block_content():
    """Claude can return content as a list of blocks; nodes read .text."""
    from langchain_core.messages import AIMessage

    blocks = [{"type": "thinking", "thinking": "..."}, {"type": "text", "text": "A passage."}]
    assert AIMessage(content=blocks).text == "A passage."
    assert AIMessage(content="A passage.").text == "A passage."
