"""The inference engine: load models lazily, run encode, unload explicitly."""

from __future__ import annotations

import time
from typing import Any

from open_brain_runtime.core.config import Config
from open_brain_runtime.core.device import DeviceInfo, detect_device
from open_brain_runtime.core.exceptions import (
    NotLoadedError,
    UnsupportedCapabilityError,
    ValidationError,
)
from open_brain_runtime.core.model_manager import ModelManager
from open_brain_runtime.core.provenance import collect_provenance
from open_brain_runtime.data.formats import validate_recording
from open_brain_runtime.data.recording import BrainRecording
from open_brain_runtime.models.loader import load_adapter
from open_brain_runtime.models.manifest import ModelManifest


class ModelHandle:
    """A loaded model: thin wrapper over its adapter with provenance."""

    def __init__(
        self,
        adapter: Any,
        manifest: ModelManifest,
        device: DeviceInfo,
        checkpoint_hashes: dict[str, str] | None = None,
    ) -> None:
        self.adapter = adapter
        self.manifest = manifest
        self.device = device
        self.checkpoint_hashes = checkpoint_hashes or {}

    @property
    def id(self) -> str:
        return self.manifest.id

    def encode(self, recording: BrainRecording, **kwargs: Any) -> dict[str, Any]:
        if "encode" not in self.manifest.capabilities:
            raise UnsupportedCapabilityError(
                f"Model '{self.id}' does not support 'encode'. "
                f"Capabilities: {self.manifest.capabilities}"
            )
        modality = kwargs.pop("modality", None) or recording.modality
        if modality not in self.manifest.modalities:
            raise ValidationError(
                f"Modality '{modality}' is not supported by '{self.id}'. "
                f"Supported: {self.manifest.modalities}"
            )
        validate_recording(recording)
        self.adapter.validate_input(recording, modality=modality)
        start = time.perf_counter()
        output = self.adapter.encode(recording, modality=modality, **kwargs)
        duration = time.perf_counter() - start
        return {
            "model": self.manifest.id,
            "model_version": self.manifest.version,
            "task": "encode",
            "output": output,
            "metadata": {
                "modality": modality,
                "device": self.device.resolved,
                "duration_seconds": round(duration, 4),
            },
            "provenance": collect_provenance(
                model_id=self.manifest.id,
                model_version=self.manifest.version,
                checkpoint_hash=(
                    next(iter(self.checkpoint_hashes.values()), None)
                    if len(self.checkpoint_hashes) == 1
                    else self.checkpoint_hashes or None
                ),
                device=self.device.resolved,
                input_format=recording.source_format or "unknown",
                modality=modality,
                sampling_rate=recording.sampling_rate,
                preprocessing=(
                    output.get("preprocessing")
                    if isinstance(output, dict)
                    else recording.metadata.get("preprocessing")
                ),
                inference_params=kwargs or None,
            ),
        }

    def unload(self) -> None:
        self.adapter.unload()


class BrainRuntime:
    """Entry point for the Python SDK."""

    def __init__(self, config: Config | None = None) -> None:
        self.config = config or Config()
        self.manager = ModelManager(self.config)
        self._loaded: dict[str, ModelHandle] = {}

    # -- queries --------------------------------------------------------

    def list_models(self) -> list[ModelManifest]:
        return self.manager.registry.list()

    def get_model(self, model_id: str) -> ModelManifest:
        return self.manager.get_manifest(model_id)

    def device_info(self) -> DeviceInfo:
        return detect_device()

    # -- lifecycle ------------------------------------------------------

    def load(self, model_id: str, device: str = "auto") -> ModelHandle:
        if model_id in self._loaded:
            return self._loaded[model_id]
        manifest = self.manager.get_manifest(model_id, installed_only=True)
        info = detect_device(device)
        if info.resolved not in manifest.supported_devices:
            raise ValidationError(
                f"Device '{info.resolved}' not supported by '{model_id}'. "
                f"Supported: {manifest.supported_devices}"
            )
        adapter = load_adapter(manifest, model_dir=self.manager.model_dir(model_id))
        adapter.load(device=info.resolved)
        handle = ModelHandle(
            adapter,
            manifest,
            info,
            checkpoint_hashes=self.manager.checkpoint_hashes(model_id),
        )
        self._loaded[model_id] = handle
        self.manager.mark_loaded(model_id, info.resolved)
        return handle

    def unload(self, model_id: str) -> None:
        handle = self._loaded.pop(model_id, None)
        if handle is None:
            raise NotLoadedError(f"Model '{model_id}' is not loaded.")
        handle.unload()
        self.manager.mark_unloaded(model_id)

    def get_loaded(self, model_id: str) -> ModelHandle:
        try:
            return self._loaded[model_id]
        except KeyError:
            raise NotLoadedError(f"Model '{model_id}' is not loaded.") from None

    def loaded_ids(self) -> list[str]:
        return sorted(self._loaded)
