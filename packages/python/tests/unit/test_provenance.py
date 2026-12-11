import json

from open_brain_runtime.core.provenance import collect_provenance, write_provenance


def test_collect_provenance_fields():
    prov = collect_provenance(
        model_id="universal-brain",
        model_version="latest",
        checkpoint_hash={"weights.bin": "abc123"},
        device="cpu",
        input_format="fif",
        modality="eeg",
        sampling_rate=250.0,
        preprocessing={"resample": True},
        inference_params={"batch": 4},
    )
    assert prov["model_id"] == "universal-brain"
    assert prov["checkpoint_hash"] == {"weights.bin": "abc123"}
    assert prov["device"] == "cpu"
    assert prov["input_format"] == "fif"
    assert prov["modality"] == "eeg"
    assert prov["sampling_rate"] == 250.0
    assert prov["preprocessing"] == {"resample": True}
    assert prov["inference_params"] == {"batch": 4}
    assert prov["timestamp"]
    assert prov["python_version"]


def test_collect_provenance_defaults():
    prov = collect_provenance(
        model_id="m",
        model_version="v",
        checkpoint_hash=None,
        device="cpu",
        input_format="npy",
        modality=None,
        sampling_rate=None,
    )
    assert prov["preprocessing"] == {}
    assert prov["inference_params"] == {}
    assert prov["checkpoint_hash"] is None


def test_write_provenance(tmp_path):
    prov = collect_provenance(
        model_id="m",
        model_version="v",
        checkpoint_hash=None,
        device="cpu",
        input_format="npy",
        modality="eeg",
        sampling_rate=None,
    )
    out = tmp_path / "nested" / "provenance.json"
    write_provenance(prov, out)
    assert json.loads(out.read_text())["model_id"] == "m"
