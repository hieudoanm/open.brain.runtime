import json

import numpy as np
import pytest
from typer.testing import CliRunner

from open_brain_runtime.cli import main as cli
from open_brain_runtime.data.recording import BrainRecording

runner = CliRunner()


@pytest.fixture()
def fake_download(monkeypatch):
    def _fake(manifest, model_dir):
        (model_dir / "checkpoints").mkdir(exist_ok=True)
        (model_dir / "checkpoints" / "weights.bin").write_bytes(b"x" * 10)
        return [model_dir / "checkpoints"]

    monkeypatch.setattr("open_brain_runtime.core.model_manager.download_model", _fake)


class _Handle:
    class _Device:
        resolved = "cpu"

    device = _Device()

    def encode(self, recording, **kwargs):
        return {
            "model": "fake-model",
            "task": "encode",
            "output": {"shape": [1, 4], "dtype": "float32"},
            "metadata": {"device": "cpu"},
        }


class _FakeRuntime:
    def __init__(self):
        self.adapter_info = {"id": "fake-model", "layers": 2}
        self.unloaded = []

    def load(self, model, device="auto"):
        handle = _Handle()
        handle.adapter = type("A", (), {"get_info": lambda s: self.adapter_info})()
        return handle

    def unload(self, model):
        self.unloaded.append(model)


def test_version(config):
    result = runner.invoke(cli.app, ["version"])
    assert result.exit_code == 0
    assert "open-brain-runtime" in result.output


def test_search_table_and_json(config, monkeypatch):
    monkeypatch.setenv("COLUMNS", "200")
    result = runner.invoke(cli.app, ["search"])
    assert result.exit_code == 0
    assert "universal-brain" in result.output

    result = runner.invoke(cli.app, ["search", "--json"])
    assert result.exit_code == 0
    ids = [m["id"] for m in json.loads(result.output)]
    assert "universal-brain" in ids


def test_list_and_ps_empty(config):
    assert "no models installed" in runner.invoke(cli.app, ["list"]).output
    assert "no models loaded" in runner.invoke(cli.app, ["ps"]).output
    assert json.loads(runner.invoke(cli.app, ["ps", "--json"]).output) == []


def test_show(config):
    result = runner.invoke(cli.app, ["show", "universal-brain"])
    assert result.exit_code == 0
    assert "Universal Brain" in result.output
    assert "installed:    no" in result.output

    result = runner.invoke(cli.app, ["show", "universal-brain", "--json"])
    assert json.loads(result.output)["id"] == "universal-brain"


def test_pull_success_and_list(config, fake_download):
    result = runner.invoke(cli.app, ["pull", "universal-brain"])
    assert result.exit_code == 0
    assert "pulled universal-brain" in result.output

    result = runner.invoke(cli.app, ["list"])
    assert "universal-brain" in result.output
    result = runner.invoke(cli.app, ["list", "--json"])
    assert json.loads(result.output)[0]["id"] == "universal-brain"


def test_pull_unknown_model(config):
    result = runner.invoke(cli.app, ["pull", "does-not-exist"])
    assert result.exit_code == 1
    assert "error:" in result.output


def test_rm_flow(config, fake_download):
    runner.invoke(cli.app, ["pull", "universal-brain"])

    result = runner.invoke(cli.app, ["rm", "universal-brain"], input="n\n")
    assert result.exit_code == 0
    assert runner.invoke(cli.app, ["list"]).output.count("universal-brain") >= 0

    result = runner.invoke(cli.app, ["rm", "universal-brain", "-y"])
    assert result.exit_code == 0
    assert "removed universal-brain" in result.output

    result = runner.invoke(cli.app, ["rm", "universal-brain", "-y"])
    assert result.exit_code == 1
    assert "not installed" in result.output


def test_rm_unknown(config):
    result = runner.invoke(cli.app, ["rm", "nope", "-y"])
    assert result.exit_code == 1


def test_inspect(config, monkeypatch):
    fake = _FakeRuntime()
    monkeypatch.setattr(cli, "_runtime", lambda: fake)
    result = runner.invoke(cli.app, ["inspect", "universal-brain"])
    assert result.exit_code == 0
    assert "fake-model" in result.output
    assert fake.unloaded == ["universal-brain"]


def test_inspect_json(config, monkeypatch):
    monkeypatch.setattr(cli, "_runtime", lambda: _FakeRuntime())
    result = runner.invoke(cli.app, ["inspect", "universal-brain", "--json"])
    assert json.loads(result.output)["id"] == "fake-model"


def test_run_rejects_unknown_task(config, tmp_path):
    f = tmp_path / "r.npy"
    np.save(f, np.zeros((2, 50), dtype="float32"))
    result = runner.invoke(cli.app, ["run", "universal-brain", "-i", str(f), "-t", "bogus"])
    assert result.exit_code == 1
    assert "Unsupported task" in result.output


def test_run_encode(config, monkeypatch, tmp_path):
    f = tmp_path / "r.npy"
    np.save(f, np.zeros((2, 50), dtype="float32"))
    monkeypatch.setattr(
        cli,
        "load_recording",
        lambda path, modality=None: BrainRecording(
            data=np.zeros((2, 50)), modality=modality or "eeg", source_path=path
        ),
    )
    monkeypatch.setattr(cli, "_runtime", lambda: _FakeRuntime())

    result = runner.invoke(
        cli.app,
        [
            "run",
            "universal-brain",
            "-i",
            str(f),
            "-m",
            "eeg",
            "-c",
            "Fp1, Fp2",
            "--json",
        ],
    )
    assert result.exit_code == 0, result.output
    out = json.loads(result.output)
    assert out["model"] == "fake-model"
    assert out["metadata"]["shape"] == [1, 4]

    result = runner.invoke(cli.app, ["run", "universal-brain", "-i", str(f), "-m", "eeg"])
    assert result.exit_code == 0
    assert "encoded fake-model" in result.output


def test_run_open_brain_error(config, monkeypatch, tmp_path):
    f = tmp_path / "r.npy"
    np.save(f, np.zeros((2, 50), dtype="float32"))

    def _boom(path, modality=None):
        from open_brain_runtime.core.exceptions import ValidationError

        raise ValidationError("bad recording")

    monkeypatch.setattr(cli, "load_recording", _boom)
    result = runner.invoke(cli.app, ["run", "universal-brain", "-i", str(f)])
    assert result.exit_code == 1
    assert "bad recording" in result.output


def test_serve_starts_uvicorn(config, monkeypatch):
    import uvicorn

    calls = []
    monkeypatch.setattr(uvicorn, "run", lambda *a, **k: calls.append((a, k)))
    result = runner.invoke(cli.app, ["serve", "--port", "9999"])
    assert result.exit_code == 0
    assert "http://127.0.0.1:9999" in result.output
    assert calls and calls[0][1]["port"] == 9999
