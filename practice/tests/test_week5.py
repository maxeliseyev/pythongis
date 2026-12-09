"""Engineering checks: CLI, configuration, isolated data and retry."""
import subprocess
import sys

import pytest
import requests

from pythongis.api import get_json
from pythongis.cli import main


@pytest.mark.parametrize("command", ["demo", "normalize", "density", "ndvi", "map"])
def test_commands_on_fixture(command, demo_raw, tmp_path):
    # Reuse a fresh fixture per case, not the student's working directory.
    raw = tmp_path / "data" / "raw"
    raw.parent.mkdir()
    demo_raw.rename(raw)
    if command == "demo":
        # Generator protects an existing dataset.
        assert main([command, "--root", str(tmp_path)]) == 1
    else:
        assert main([command, "--root", str(tmp_path)]) == 0


def test_cli_pipeline(tmp_path):
    config = tmp_path / "config.toml"
    config.write_text('[project]\nroot = "project"\n', encoding="utf-8")
    for command in ("demo", "normalize", "density", "ndvi", "map"):
        result = subprocess.run(
            [sys.executable, "-m", "pythongis", command, "--config", str(config)],
            capture_output=True, text=True, check=False,
        )
        assert result.returncode == 0, result.stderr
    root = tmp_path / "project"
    assert (root / "output/ndvi.tif").exists()
    assert "NDVI" in (root / "output/demo_map.html").read_text(encoding="utf-8")


def test_retry_transient(monkeypatch):
    calls = []
    def get(url, timeout):
        calls.append((url, timeout))
        if len(calls) == 1:
            raise requests.Timeout("slow")
        class Response:
            def raise_for_status(self): pass
            def json(self): return {"elements": []}
        return Response()
    monkeypatch.setattr(requests, "get", get)
    monkeypatch.setattr("pythongis.api.time.sleep", lambda _: None)
    assert get_json("https://example.invalid", attempts=2) == {"elements": []}
    assert len(calls) == 2


def test_no_retry_for_client_error(monkeypatch):
    calls = []
    def get(url, timeout):
        calls.append(url)
        response = requests.Response()
        response.status_code = 400
        raise requests.HTTPError("bad request", response=response)
    monkeypatch.setattr(requests, "get", get)
    with pytest.raises(requests.HTTPError):
        get_json("https://example.invalid")
    assert len(calls) == 1


def test_bad_config_returns_error(tmp_path, caplog):
    config = tmp_path / "bad.toml"
    config.write_text("[project\n", encoding="utf-8")
    assert main(["demo", "--config", str(config)]) == 1
    assert "ERROR" in caplog.text
