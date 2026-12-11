"""Load recordings from files into BrainRecording objects.

Format loaders never resample, filter or modify the data — they only extract
metadata. Model-specific preprocessing belongs to the adapter/upstream model.
"""

from __future__ import annotations

from pathlib import Path

from open_brain_runtime.core.exceptions import ValidationError
from open_brain_runtime.data.recording import BrainRecording

_FORMATS = {
    ".npy": "numpy",
    ".npz": "numpy",
    ".fif": "mne",
    ".edf": "mne",
    ".bdf": "mne",
    ".vhdr": "mne",
    ".snirf": "mne",
    ".nir": "mne",
    ".hdr": "mne",
}


def load_recording(path: str | Path, modality: str | None = None) -> BrainRecording:
    """Load a recording file. Format is inferred from the extension."""
    path = Path(path)
    fmt = _FORMATS.get(path.suffix.lower())
    if fmt is None:
        raise ValidationError(
            f"Unsupported file format '{path.suffix}'. Supported: {sorted(set(_FORMATS.values()))}"
        )
    loader = {"numpy": _load_numpy, "mne": _load_mne}[fmt]
    return loader(path, modality)


def _load_numpy(path: Path, modality: str | None) -> BrainRecording:
    try:
        import numpy as np
    except ImportError as e:
        raise ValidationError(
            "Reading .npy files requires NumPy: pip install 'open-brain-runtime[models]'"
        ) from e
    arr = np.load(path)
    if not isinstance(arr, np.ndarray):
        arr = arr[arr.files[0]] if hasattr(arr, "files") else np.asarray(arr)
    if arr.ndim not in (2, 3):
        raise ValidationError(f"NumPy recording must be 2D or 3D, got {arr.ndim}D")
    return BrainRecording(
        data=arr,
        modality=modality or "eeg",
        sampling_rate=_meta_float(path, "sampling_rate"),
        channel_names=[f"ch{i}" for i in range(arr.shape[-2] if arr.ndim == 3 else arr.shape[0])],
        source_path=path,
        source_format="numpy",
        metadata={"shape": list(arr.shape), "dtype": str(arr.dtype)},
    )


def _load_mne(path: Path, modality: str | None) -> BrainRecording:
    try:
        import mne
    except ImportError as e:
        raise ValidationError(
            "Reading this format requires MNE-Python: pip install 'open-brain-runtime[models]'"
        ) from e
    # mne.io.read_raw auto-detects fif/edf/bdf/vhdr/snirf/etc.
    raw = mne.io.read_raw(path, preload=False, verbose="ERROR")
    picks = mne.pick_types(raw.info, meg=True, eeg=True, fnirs=True, seeg=True, ecog=True)
    ch_names = [raw.ch_names[i] for i in picks]
    ch_types = [raw.get_channel_types(picks=[i])[0] for i in picks]
    return BrainRecording(
        data=path,  # upstream processor reads the path itself
        modality=modality or _guess_modality(ch_types),
        sampling_rate=raw.info["sfreq"],
        channel_names=ch_names,
        channel_types=ch_types,
        units=_pick_units(ch_types),
        source_path=path,
        source_format=path.suffix.lstrip(".").lower(),
        metadata={"n_times": raw.n_times, "duration_s": raw.times[-1] if raw.n_times else 0.0},
    )


def _guess_modality(ch_types: list[str]) -> str:
    if any(t.startswith("fnirs") for t in ch_types):
        return "fnirs"
    if any(t in ("seeg", "ecog", "dbs") for t in ch_types):
        return "ieeg"
    if any(t.startswith("meg") or t == "mag" or t == "grad" for t in ch_types):
        return "meg"
    return "eeg"


def _pick_units(ch_types: list[str]) -> str | None:
    for t in ch_types:
        if t in ("eeg", "seeg", "ecog"):
            return "V"
        if t.startswith("fnirs"):
            return "M"
        if t in ("meg", "mag", "grad"):
            return "T"
    return None


def _meta_float(path: Path, key: str) -> float | None:
    sidecar = path.with_suffix(path.suffix + ".json")
    if sidecar.is_file():
        import json

        try:
            return float(json.loads(sidecar.read_text())[key])
        except (KeyError, ValueError):
            return None
    return None


def validate_recording(rec: BrainRecording) -> None:
    """Basic sanity checks every adapter can rely on."""
    if rec.sampling_rate is not None and rec.sampling_rate <= 0:
        raise ValidationError(f"Invalid sampling rate: {rec.sampling_rate}")
    if rec.data is None:
        raise ValidationError("Recording has no data")
