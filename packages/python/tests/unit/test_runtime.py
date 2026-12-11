import sys
import types

import numpy as np
import pytest

from open_brain_runtime.core.exceptions import ModelNotInstalledError, ValidationError
from open_brain_runtime.core.runtime import BrainRuntime
from open_brain_runtime.data.formats import load_recording, validate_recording
from open_brain_runtime.data.recording import BrainRecording
from open_brain_runtime.models.base import BaseModelAdapter


class FakeAdapter(BaseModelAdapter):
    """Test adapter injected via sys.modules."""

    def __init__(self, model_dir=None):
        self.loaded = False

    def load(self, device="auto"):
        self.loaded = True

    def unload(self):
        self.loaded = False

    def validate_input(self, data, modality=None):
        if data.modality == "fmri":
            raise ValidationError("no fmri in fake")

    def encode(self, data, **kwargs):
        return {"embeddings": np.zeros((1, 4)), "shape": [1, 4], "dtype": "float32"}

    def get_info(self):
        return {"id": "fake-model"}


@pytest.fixture()
def fake_runtime(config, tmp_path):
    mod = types.ModuleType("fake_adapter_mod")
    mod.FakeAdapter = FakeAdapter
    sys.modules["fake_adapter_mod"] = mod

    manifest_dir = tmp_path / "manifests"
    manifest_dir.mkdir()
    (manifest_dir / "fake.yaml").write_text(
        """
id: fake-model
name: Fake Model
modalities: [eeg]
capabilities: [encode]
adapter:
  module: fake_adapter_mod
  class: FakeAdapter
artifacts:
  - name: checkpoint
    source: huggingface
    repository: fake/repo
supported_devices: [cpu]
"""
    )
    from open_brain_runtime.core.registry import Registry

    class FakeRegistry(Registry):
        def __init__(self):
            super().__init__(extra_dirs=[manifest_dir])

    rt = BrainRuntime(config)
    rt.manager.registry = FakeRegistry()
    (config.models_dir / "fake-model").mkdir(parents=True, exist_ok=True)
    return rt


def test_runtime_load_encode_unload(fake_runtime):
    rt = fake_runtime
    handle = rt.load("fake-model", device="cpu")
    assert handle.adapter.loaded
    assert "fake-model" in rt.loaded_ids()

    rec = BrainRecording(data=np.zeros((2, 100)), modality="eeg", sampling_rate=200.0)
    result = handle.encode(rec)
    assert result["task"] == "encode"
    assert result["metadata"]["device"] == "cpu"
    assert result["output"]["shape"] == [1, 4]

    rt.unload("fake-model")
    assert not handle.adapter.loaded
    assert rt.loaded_ids() == []


def test_encode_unsupported_modality(fake_runtime):
    handle = fake_runtime.load("fake-model", device="cpu")
    rec = BrainRecording(data="x", modality="fmri")
    with pytest.raises(ValidationError):
        handle.encode(rec, modality="fmri")


def test_load_requires_installation(config):
    rt = BrainRuntime(config)
    with pytest.raises(ModelNotInstalledError):
        rt.load("universal-brain")  # not installed


def test_numpy_loader(tmp_path):
    arr = np.random.randn(4, 1000).astype("float32")
    p = tmp_path / "rec.npy"
    np.save(p, arr)
    rec = load_recording(p, modality="eeg")
    assert rec.source_format == "numpy"
    assert rec.data.shape == (4, 1000)
    validate_recording(rec)


def test_numpy_loader_rejects_1d(tmp_path):
    p = tmp_path / "bad.npy"
    np.save(p, np.zeros(10))
    with pytest.raises(ValidationError):
        load_recording(p)


def test_unsupported_format(tmp_path):
    p = tmp_path / "rec.xyz"
    p.write_text("x")
    with pytest.raises(ValidationError):
        load_recording(p)


def test_device_info(fake_runtime):
    info = fake_runtime.device_info()
    assert info.resolved in info.available


def test_get_loaded_unknown_raises(fake_runtime):
    from open_brain_runtime.core.exceptions import NotLoadedError

    with pytest.raises(NotLoadedError):
        fake_runtime.get_loaded("fake-model")


def test_loaded_state_corrupt_json(config):
    config.ensure_dirs()
    config.state_file.write_text("{not json")
    rt = BrainRuntime(config)
    assert rt.manager.loaded_models() == []


def test_checkpoint_hashes_missing_metadata(fake_runtime):
    assert fake_runtime.manager.checkpoint_hashes("fake-model") == {}
