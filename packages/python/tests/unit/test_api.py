import pytest
from fastapi.testclient import TestClient

from open_brain_runtime.api.app import create_app
from open_brain_runtime.core.runtime import BrainRuntime


@pytest.fixture()
def client(config):
    return TestClient(create_app(BrainRuntime(config)))


def test_health_and_version(client):
    assert client.get("/api/health").json()["status"] == "ok"
    assert "version" in client.get("/api/version").json()


def test_list_models_includes_universal_brain(client):
    models = client.get("/api/models").json()
    ids = [m["id"] for m in models]
    assert "universal-brain" in ids
    ub = next(m for m in models if m["id"] == "universal-brain")
    assert ub["license"]["weights"] == "CC-BY-NC-4.0"
    assert ub["installed"] is False  # fresh tmp config


def test_get_unknown_model_404(client):
    assert client.get("/api/models/nope").status_code == 404


def test_encode_requires_path(client):
    resp = client.post(
        "/api/encode", json={"model": "universal-brain", "input": {}, "modality": "eeg"}
    )
    assert resp.status_code == 422


def test_encode_missing_model_400(client, tmp_path):
    f = tmp_path / "r.npy"
    import numpy as np

    np.save(f, np.zeros((2, 100), dtype="float32"))
    resp = client.post(
        "/api/encode",
        json={"model": "universal-brain", "input": {"path": str(f)}, "modality": "eeg"},
    )
    assert resp.status_code == 400


class _FakeHandle:
    class _Device:
        resolved = "cpu"

    device = _Device()

    def encode(self, recording, **kwargs):
        return {
            "model": "fake",
            "task": "encode",
            "output": {"shape": [1, 4], "dtype": "float32"},
            "metadata": {"device": "cpu"},
            "provenance": {"model_id": "fake"},
        }


class _FakeRuntime:
    def __init__(self):
        import types

        self.manager = types.SimpleNamespace(is_installed=lambda mid: True)

    def loaded_ids(self):
        return []

    def list_models(self):
        return []

    def get_model(self, model_id):
        from open_brain_runtime.core.exceptions import ModelNotFoundError

        raise ModelNotFoundError(model_id)

    def load(self, model_id, device="auto"):
        return _FakeHandle()

    def unload(self, model_id):
        pass


def test_load_unload_encode_with_fake_runtime(config, tmp_path):
    client = TestClient(create_app(_FakeRuntime()))

    resp = client.post("/api/models/fake/load", params={"device": "cpu"})
    assert resp.status_code == 200
    assert resp.json()["device"] == "cpu"

    resp = client.post("/api/models/fake/unload")
    assert resp.status_code == 200
    assert resp.json()["status"] == "unloaded"

    f = tmp_path / "r.npy"
    import numpy as np

    np.save(f, np.zeros((2, 100), dtype="float32"))
    resp = client.post(
        "/api/encode",
        json={
            "model": "fake",
            "input": {"path": str(f)},
            "modality": "eeg",
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "completed"
    assert body["output"]["shape"] == [1, 4]
    assert body["output"]["dtype"] == "float32"
    assert body["request_id"]
