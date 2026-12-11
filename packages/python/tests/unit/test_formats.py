import json

import numpy as np
import pytest

from open_brain_runtime.core.exceptions import ValidationError
from open_brain_runtime.data.formats import (
    _guess_modality,
    _pick_units,
    load_recording,
    validate_recording,
)
from open_brain_runtime.data.recording import BrainRecording


def test_load_npy_2d(tmp_path):
    f = tmp_path / "rec.npy"
    np.save(f, np.random.randn(4, 100).astype("float32"))
    rec = load_recording(f)
    assert rec.source_format == "numpy"
    assert rec.modality == "eeg"
    assert rec.channel_names == [f"ch{i}" for i in range(4)]
    assert rec.metadata["shape"] == [4, 100]
    assert rec.sampling_rate is None


def test_load_npy_modality_override_and_sidecar(tmp_path):
    f = tmp_path / "rec.npy"
    np.save(f, np.random.randn(2, 3, 50).astype("float32"))
    f.with_suffix(".npy.json").write_text(json.dumps({"sampling_rate": 250.0}))
    rec = load_recording(f, modality="meg")
    assert rec.modality == "meg"
    assert rec.sampling_rate == 250.0
    assert rec.channel_names == [f"ch{i}" for i in range(3)]


def test_load_npz(tmp_path):
    f = tmp_path / "rec.npz"
    np.savez(f, data=np.zeros((3, 20), dtype="float32"))
    rec = load_recording(f)
    assert rec.metadata["shape"] == [3, 20]


def test_load_unsupported_format(tmp_path):
    f = tmp_path / "rec.txt"
    f.write_text("nope")
    with pytest.raises(ValidationError, match="Unsupported file format"):
        load_recording(f)


def test_load_npy_bad_ndim(tmp_path):
    f = tmp_path / "rec.npy"
    np.save(f, np.zeros(10, dtype="float32"))
    with pytest.raises(ValidationError, match="2D or 3D"):
        load_recording(f)


def test_load_mne_fif(tmp_path):
    mne = pytest.importorskip("mne")
    raw = mne.io.RawArray(
        np.random.randn(3, 100).astype("float32") * 1e-6,
        mne.create_info(["Fp1", "Fp2", "Cz"], 250.0, "eeg"),
    )
    f = tmp_path / "rec_raw.fif"
    raw.save(f, overwrite=True, verbose="ERROR")
    rec = load_recording(f)
    assert rec.source_format == "fif"
    assert rec.modality == "eeg"
    assert rec.sampling_rate == pytest.approx(250.0)
    assert set(rec.channel_names) == {"Fp1", "Fp2", "Cz"}


def test_guess_modality():
    assert _guess_modality(["eeg"]) == "eeg"
    assert _guess_modality(["mag", "grad"]) == "meg"
    assert _guess_modality(["seeg"]) == "ieeg"
    assert _guess_modality(["ecog"]) == "ieeg"
    assert _guess_modality(["fnirs_od", "eeg"]) == "fnirs"
    assert _guess_modality([]) == "eeg"


def test_pick_units():
    assert _pick_units(["eeg", "eeg"]) == "V"
    assert _pick_units(["seeg"]) == "V"
    assert _pick_units(["mag"]) == "T"
    assert _pick_units(["fnirs_od"]) == "M"
    assert _pick_units(["eeg", "fnirs_od"]) == "V"
    assert _pick_units([]) is None


def test_validate_recording():
    rec = BrainRecording(data=np.zeros((1, 10)), modality="eeg")
    validate_recording(rec)
    with pytest.raises(ValidationError, match="sampling rate"):
        validate_recording(
            BrainRecording(data=np.zeros((1, 10)), modality="eeg", sampling_rate=-1.0)
        )
    with pytest.raises(ValidationError, match="no data"):
        validate_recording(BrainRecording(data=None, modality="eeg"))
