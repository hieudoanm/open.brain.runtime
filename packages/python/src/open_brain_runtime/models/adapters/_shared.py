"""Shared EEG ingestion pipeline for braindecode-family adapters.

Every braindecode adapter needs the same steps: read EEG channels, enforce an
explicit channel selection, resample to the checkpoint's sfreq, scale, and cut
non-overlapping windows. This module owns those steps so adapters only declare
their model-specific constants (n_chans, sfreq, n_times, scaling).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np

from open_brain_runtime.core.exceptions import ModelDependencyError, ValidationError
from open_brain_runtime.data.recording import BrainRecording


def read_raw(path: Path, preload: bool = True):
    try:
        import mne
    except ImportError as e:
        raise ModelDependencyError(
            "Reading recordings requires MNE-Python: pip install 'open-brain-runtime[models]'"
        ) from e
    return mne.io.read_raw(path, preload=preload, verbose="ERROR")


def channel_picks(raw, kind: str = "eeg") -> list[int]:
    """MNE picks for a channel kind: 'eeg' or 'ieeg' (seeg/ecog/dbs)."""
    import mne

    if kind == "ieeg":
        return mne.pick_types(raw.info, seeg=True, ecog=True, dbs=True)
    if kind == "meg":
        return mne.pick_types(raw.info, meg=True)
    return mne.pick_types(raw.info, eeg=True, seeg=False, ecog=False)


def select_channels(names: list[str], channels: list[str]) -> list[int]:
    """Map requested channel names to indices. Explicit subset selection."""
    idx = []
    for c in channels:
        try:
            idx.append(names.index(c))
        except ValueError:
            raise ValidationError(f"Channel '{c}' not in recording. Available: {names}") from None
    return idx


def recording_info(data: BrainRecording, kind: str = "eeg") -> dict[str, Any]:
    """Channel count/names/sfreq without loading data (preload=False)."""
    if data.source_path is not None or isinstance(data.data, (str, Path)):
        path = data.source_path or Path(data.data)
        raw = read_raw(path, preload=False)
        picks = channel_picks(raw, kind)
        return {
            "n_channels": len(picks),
            "channel_names": [raw.ch_names[i] for i in picks],
            "sfreq": raw.info["sfreq"],
        }
    arr = np.asarray(data.data)
    if arr.ndim == 3:
        arr = arr[0]
    n_ch = arr.shape[0] if arr.ndim == 2 else arr.size
    names = data.channel_names or [f"ch{i}" for i in range(n_ch)]
    return {
        "n_channels": n_ch,
        "channel_names": names[:n_ch],
        "sfreq": data.sampling_rate,
    }


def extract_eeg(
    data: BrainRecording,
    kwargs: dict[str, Any],
    n_chans: int | None,
    kind: str = "eeg",
) -> tuple[np.ndarray, list[str], float]:
    """Return (n_chans, n_samples) float32 volts + channel names + sfreq.

    ``n_chans=None`` means any channel count is accepted. Otherwise the count
    must match exactly, or the caller passes ``channels=[names...]``.
    """
    channels = kwargs.get("channels")

    if data.source_path is not None or isinstance(data.data, (str, Path)):
        path = data.source_path or Path(data.data)
        raw = read_raw(path, preload=True)
        raw.pick(channel_picks(raw, kind))
        sfreq = raw.info["sfreq"]
        names = list(raw.ch_names)
        if channels is not None:
            idx = select_channels(names, channels)
            raw.pick(idx)
            names = [names[i] for i in idx]
        arr = raw.get_data().astype(np.float32)
    else:
        arr = np.asarray(data.data, dtype=np.float32)
        if arr.ndim == 3:
            arr = arr[0]
        if arr.ndim == 1:
            arr = arr[None, :]
        names = list(data.channel_names) or [f"ch{i}" for i in range(arr.shape[0])]
        sfreq = data.sampling_rate or 0.0
        if channels is not None:
            idx = select_channels(names, channels)
            arr = arr[idx]
            names = [names[i] for i in idx]

    if n_chans is not None and arr.shape[0] != n_chans:
        raise ValidationError(
            f"After channel selection got {arr.shape[0]} channels, "
            f"model expects {n_chans}. Pass channels=[...names...] to select "
            f"a subset explicitly."
        )
    if arr.shape[0] == 0:
        raise ValidationError(f"No {kind} channels found in recording.")
    return arr, names, float(sfreq)


def resample(arr: np.ndarray, sfreq_from: float, sfreq_to: float) -> np.ndarray:
    """FFT resample along time axis (explicit preprocessing step)."""
    if sfreq_from == sfreq_to:
        return arr
    n_out = int(round(arr.shape[1] * sfreq_to / sfreq_from))
    if n_out <= 0:
        raise ValidationError("Resampling produced an empty signal.")
    try:
        from scipy.signal import resample
    except ImportError as e:
        raise ModelDependencyError(
            "Resampling requires SciPy (installed with 'open-brain-runtime[models]')"
        ) from e
    return resample(arr, n_out, axis=1).astype(np.float32)


def scale_p95(x: np.ndarray) -> np.ndarray:
    """Per-channel scale by 95th percentile of |x| (OpenEEGBench BIOT norm)."""
    s = np.percentile(np.abs(x), 95, axis=1, keepdims=True)
    s[s == 0] = 1.0
    return (x / s).astype(np.float32)


def scale_uv_div100(x: np.ndarray) -> np.ndarray:
    """Volts -> microvolts / 100 (OpenEEGBench LaBraM/CBraMod norm)."""
    return (x * 1e6 / 100.0).astype(np.float32)


def scale_minmax(x: np.ndarray) -> np.ndarray:
    """Per-channel min-max to [-1, 1] (OpenEEGBench BENDR norm)."""
    lo = x.min(axis=1, keepdims=True)
    hi = x.max(axis=1, keepdims=True)
    rng = hi - lo
    rng[rng == 0] = 1.0
    return ((x - lo) / rng * 2 - 1).astype(np.float32)


def window(x: np.ndarray, n: int) -> list[np.ndarray]:
    n_win = x.shape[1] // n
    return [x[:, i * n : (i + 1) * n] for i in range(n_win)]
