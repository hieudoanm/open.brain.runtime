"""Base class for braindecode-family EEG foundation models.

Subclasses declare the model class, checkpoint repo, constructor kwargs and
preprocessing constants; the shared EEG pipeline lives in ``_shared``.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np

from open_brain_runtime.core.exceptions import (
    ModelDependencyError,
    NotLoadedError,
    ValidationError,
)
from open_brain_runtime.data.recording import BrainRecording
from open_brain_runtime.models.adapters import _shared as sh
from open_brain_runtime.models.base import BaseModelAdapter


class BraindecodeEegAdapter(BaseModelAdapter):
    """EEG encoder via a braindecode model with ``return_features`` support."""

    # -- subclass contract ----------------------------------------------------
    model_class_name: str = ""  # e.g. "BIOT", "CBraMod", "BENDR"
    init_kwargs: dict[str, Any] = {}  # extra ctor args for from_pretrained
    scale_fn: Callable[[np.ndarray], np.ndarray] = staticmethod(sh.scale_p95)
    scale_name: str = "per-channel p95 absolute"
    upstream_name: str = "braindecode"
    modality: str = "eeg"  # manifest modality this adapter accepts
    channel_kind: str = "eeg"  # MNE pick kind: "eeg" or "ieeg"
    accept_any_channels: bool = False  # True -> n_chans not enforced

    def __init__(self, model_dir: Path | None = None) -> None:
        self._model_dir = model_dir
        self._model = None
        self._device = "cpu"

    # -- lifecycle ---------------------------------------------------------

    def load(self, device: str = "auto") -> None:
        try:
            import braindecode.models as bd_models
            import torch
        except ImportError as e:
            raise ModelDependencyError(
                f"The '{self.manifest.id}' model requires braindecode: "
                "pip install 'open-brain-runtime[braindecode]'"
            ) from e
        cls = getattr(bd_models, self.model_class_name)
        self._model = cls.from_pretrained(self._checkpoint_ref(), **self.init_kwargs)
        self._model.to(device).eval()
        self._torch = torch
        self._device = device

    def unload(self) -> None:
        self._model = None
        self._torch = None

    # -- validation ---------------------------------------------------------

    def validate_input(self, data: BrainRecording, modality: str | None = None) -> None:
        modality = modality or data.modality
        if modality != self.modality:
            raise ValidationError(
                f"'{self.manifest.id}' supports {self.modality} only, got '{modality}'."
            )
        sh.recording_info(data, self.channel_kind)

    # -- inference ------------------------------------------------------------

    def encode(self, data: BrainRecording, **kwargs: Any) -> dict[str, Any]:
        model = self._require_model()
        torch = self._torch

        n_chans = None if self.accept_any_channels else model.n_chans
        arr, ch_names, sfreq = sh.extract_eeg(data, kwargs, n_chans, kind=self.channel_kind)
        preprocessing = {
            "resample_hz": model.sfreq,
            "resampled_from_hz": sfreq,
            "scale": self.scale_name,
            "window_samples": model.n_times,
            "channels": ch_names,
        }
        if sfreq != model.sfreq:
            arr = sh.resample(arr, sfreq, model.sfreq)
        windows = sh.window(self.scale_fn(arr), model.n_times)
        if not windows:
            raise ValidationError(
                f"Recording too short: need >= {model.n_times} samples "
                f"({model.n_times / model.sfreq:.1f} s at {model.sfreq} Hz)."
            )

        batch = torch.from_numpy(np.stack(windows)).to(self._device)
        with torch.no_grad():
            out = self._forward(model, batch, ch_names)
        emb = out["embedding"] if isinstance(out, dict) else out
        return {
            "embeddings": emb,
            "shape": list(emb.shape),
            "dtype": str(emb.dtype),
            "preprocessing": preprocessing,
        }

    def get_info(self) -> dict[str, Any]:
        m = self._model
        return {
            "id": self.manifest.id,
            "version": self.manifest.version,
            "modalities": self.manifest.modalities,
            "capabilities": self.manifest.capabilities,
            "license": self.manifest.license.model_dump(),
            "sfreq": getattr(m, "sfreq", None) if m else None,
            "n_chans": getattr(m, "n_chans", None) if m else None,
            "n_times": getattr(m, "n_times", None) if m else None,
            "upstream": self.upstream_name,
        }

    # -- helpers ----------------------------------------------------------------

    def _forward(self, model, batch, ch_names):
        """Hook for models needing extra forward kwargs (e.g. ch_names)."""
        return model(batch, return_features=True)

    def _require_model(self):
        if self._model is None:
            raise NotLoadedError("Adapter is not loaded. Call load() first.")
        return self._model

    def _checkpoint_ref(self) -> str:
        if self._model_dir is not None:
            ckpt = self._model_dir / "checkpoints" / "checkpoint"
            if ckpt.is_dir():
                return str(ckpt)
        repo = next((a.repository for a in self.manifest.artifacts if a.repository), None)
        if repo is None:
            raise ValidationError(f"Model '{self.manifest.id}' has no checkpoint artifact.")
        return repo
