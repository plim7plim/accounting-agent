import pytest

from accounting_agent.config import get_settings


def test_settings_from_environment(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("LLM_BASE_URL", "http://localhost:11434/v1/")
    monkeypatch.setenv("LLM_MODEL", "  modelo-teste ")
    monkeypatch.setenv("LLM_API_KEY", "segredo-ficticio")

    settings = get_settings()
    assert settings.base_url == "http://localhost:11434/v1"
    assert settings.model == "modelo-teste"
    assert settings.api_key == "segredo-ficticio"
    assert "segredo-ficticio" not in repr(settings)


def test_missing_model(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("LLM_MODEL", raising=False)
    with pytest.raises(ValueError, match="LLM_MODEL"):
        get_settings()
