from pathlib import Path

import pytest
import yaml

from open_brain_runtime.core.exceptions import ModelNotFoundError
from open_brain_runtime.core.registry import Registry
from open_brain_runtime.models.manifest import ModelManifest


def test_bundled_manifest_loads():
    reg = Registry()
    m = reg.get("universal-brain")
    assert m.id == "universal-brain"
    assert "eeg" in m.modalities
    assert m.license.weights == "CC-BY-NC-4.0"


def test_unknown_model_raises():
    with pytest.raises(ModelNotFoundError):
        Registry().get("does-not-exist")


def test_search_filters():
    reg = Registry()
    assert [m.id for m in reg.search("universal")] == ["universal-brain"]
    assert reg.search("fmri")  # universal-brain supports fmri
    assert reg.search("nonexistent-modality") == []


def test_manifest_roundtrip(tmp_path: Path):
    m = ModelManifest(
        id="fake",
        name="Fake",
        modalities=["eeg"],
        capabilities=["encode"],
        adapter={"module": "x", "class": "Y"},
    )
    p = tmp_path / "fake.yaml"
    p.write_text(m.to_yaml())
    assert ModelManifest.from_yaml(p).id == "fake"


def test_extra_registry_dir(tmp_path: Path):
    d = tmp_path / "extra"
    d.mkdir()
    (d / "extra.yaml").write_text(
        yaml.safe_dump(
            {
                "id": "extra-model",
                "name": "Extra",
                "modalities": ["meg"],
                "capabilities": ["encode"],
                "adapter": {"module": "x", "class": "Y"},
            }
        )
    )
    reg = Registry(extra_dirs=[d])
    assert reg.get("extra-model").modalities == ["meg"]
