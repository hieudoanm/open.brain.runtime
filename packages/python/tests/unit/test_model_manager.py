import json

import pytest

from open_brain_runtime.core.exceptions import (
    AlreadyInstalledError,
    ModelNotFoundError,
    ModelNotInstalledError,
)
from open_brain_runtime.core.model_manager import ModelManager
from open_brain_runtime.core.registry import Registry


@pytest.fixture()
def mgr(config):
    config.ensure_dirs()
    return ModelManager(config, Registry())


def test_pull_writes_manifest_and_metadata(mgr, monkeypatch):
    calls = []

    def fake_download(manifest, model_dir):
        calls.append(manifest.id)
        (model_dir / "checkpoints").mkdir(exist_ok=True)
        (model_dir / "checkpoints" / "weights.bin").write_bytes(b"x" * 10)
        return [model_dir / "checkpoints"]

    monkeypatch.setattr("open_brain_runtime.core.model_manager.download_model", fake_download)
    installed = mgr.pull("universal-brain")
    assert calls == ["universal-brain"]
    assert installed.installed
    assert (installed.path / "manifest.yaml").is_file()
    assert json.loads((installed.path / "metadata.json").read_text())["id"] == ("universal-brain")
    assert mgr.is_installed("universal-brain")


def test_pull_twice_rejected(mgr, monkeypatch):
    monkeypatch.setattr(
        "open_brain_runtime.core.model_manager.download_model",
        lambda m, d: [],
    )
    mgr.pull("universal-brain")
    with pytest.raises(AlreadyInstalledError):
        mgr.pull("universal-brain")


def test_remove(mgr, monkeypatch):
    monkeypatch.setattr("open_brain_runtime.core.model_manager.download_model", lambda m, d: [])
    mgr.pull("universal-brain")
    mgr.remove("universal-brain")
    assert not mgr.is_installed("universal-brain")
    with pytest.raises(ModelNotFoundError):
        mgr.remove("universal-brain")


def test_remove_unknown_id(mgr):
    with pytest.raises(ModelNotFoundError):
        mgr.remove("nope")


def test_get_manifest_installed_only(mgr):
    with pytest.raises(ModelNotInstalledError):
        mgr.get_manifest("universal-brain", installed_only=True)


def test_loaded_state_roundtrip(mgr):
    assert mgr.loaded_models() == []
    mgr.mark_loaded("universal-brain", "cpu")
    assert mgr.loaded_models() == [{"model": "universal-brain", "device": "cpu"}]
    mgr.mark_loaded("universal-brain", "mps")  # replaces, no dup
    assert len(mgr.loaded_models()) == 1
    mgr.mark_unloaded("universal-brain")
    assert mgr.loaded_models() == []


def test_list_installed(mgr, monkeypatch):
    assert mgr.list_installed() == []
    monkeypatch.setattr(
        "open_brain_runtime.core.model_manager.download_model",
        lambda m, d: [],
    )
    mgr.pull("universal-brain")
    installed = mgr.list_installed()
    assert [m.manifest.id for m in installed] == ["universal-brain"]
    assert installed[0].size_bytes > 0


def test_pull_records_checkpoint_hashes(mgr, monkeypatch):
    def fake_download(manifest, model_dir):
        (model_dir / "checkpoints").mkdir(exist_ok=True)
        (model_dir / "checkpoints" / "weights.safetensors").write_bytes(b"w" * 100)
        return [model_dir / "checkpoints"]

    monkeypatch.setattr("open_brain_runtime.core.model_manager.download_model", fake_download)
    mgr.pull("universal-brain")
    meta = json.loads((mgr.model_dir("universal-brain") / "metadata.json").read_text())
    assert "weights.safetensors" in meta["checkpoint_sha256"]
    assert len(meta["checkpoint_sha256"]["weights.safetensors"]) == 64


def test_pull_empty_existing_dir_allowed(mgr, monkeypatch):
    mgr.model_dir("universal-brain").mkdir(parents=True)
    monkeypatch.setattr(
        "open_brain_runtime.core.model_manager.download_model",
        lambda m, d: [],
    )
    installed = mgr.pull("universal-brain")
    assert installed.installed
