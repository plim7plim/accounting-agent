import io
import json
import sys

from accounting_agent.__main__ import main


def test_cli_with_simulated_provider(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("LLM_MODEL", "modelo-teste")
    monkeypatch.setenv("LLM_BASE_URL", "https://api.example.invalid/v1")
    monkeypatch.setenv("LLM_API_KEY", "chave-ficticia")
    monkeypatch.setattr(sys, "argv", ["accounting-agent", "Venda de mercadorias"])

    def fake_urlopen(request, *, timeout):
        assert request.full_url == "https://api.example.invalid/v1/chat/completions"
        assert request.get_header("Authorization") == "Bearer chave-ficticia"
        assert request.method == "POST"
        payload = json.loads(request.data)
        assert payload["model"] == "modelo-teste"
        assert payload["messages"][1] == {"role": "user", "content": "Venda de mercadorias"}
        assert timeout == 30
        return io.BytesIO(b'{"choices": [{"message": {"content": "RECEITA"}}]}')

    monkeypatch.setattr("accounting_agent.llm.client.urlopen", fake_urlopen)
    main()
    assert capsys.readouterr().out == "RECEITA\n"
