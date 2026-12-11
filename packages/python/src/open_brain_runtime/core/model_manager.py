"""Installed-model lifecycle: pull, list, show, inspect, rm, ps state."""

from __future__ import annotations

import json
import shutil
from dataclasses import dataclass
from pathlib import Path

from open_brain_runtime.core.config import Config
from open_brain_runtime.core.downloader import download_model
from open_brain_runtime.core.exceptions import (
    AlreadyInstalledError,
    ModelNotFoundError,
    ModelNotInstalledError,
)
from open_brain_runtime.core.registry import Registry
from open_brain_runtime.models.manifest import ModelManifest


@dataclass
class InstalledModel:
    manifest: ModelManifest
    path: Path
    size_bytes: int

    @property
    def installed(self) -> bool:
        return self.path.is_dir()


class ModelManager:
    def __init__(self, config: Config | None = None, registry: Registry | None = None) -> None:
        self.config = config or Config()
        self.registry = registry or Registry()
        self.config.ensure_dirs()

    # -- paths ---------------------------------------------------------

    def model_dir(self, model_id: str) -> Path:
        return self.config.models_dir / model_id

    # -- queries --------------------------------------------------------

    def list_installed(self) -> list[InstalledModel]:
        out = []
        if not self.config.models_dir.is_dir():
            return out
        for manifest in self.registry.list():
            path = self.model_dir(manifest.id)
            if path.is_dir():
                out.append(InstalledModel(manifest, path, _dir_size(path)))
        return out

    def is_installed(self, model_id: str) -> bool:
        return self.model_dir(model_id).is_dir()

    def get_manifest(self, model_id: str, installed_only: bool = False) -> ModelManifest:
        manifest = self.registry.get(model_id)
        if installed_only and not self.is_installed(model_id):
            raise ModelNotInstalledError(
                f"Model '{model_id}' is not installed. Run: obr pull {model_id}"
            )
        return manifest

    # -- lifecycle ------------------------------------------------------

    def pull(self, model_id: str) -> InstalledModel:
        manifest = self.registry.get(model_id)
        path = self.model_dir(model_id)
        if path.is_dir() and any(path.iterdir()):
            raise AlreadyInstalledError(f"Model '{model_id}' is already installed.")
        path.mkdir(parents=True, exist_ok=True)
        (path / "manifest.yaml").write_text(manifest.to_yaml())
        download_model(manifest, path)
        (path / "metadata.json").write_text(
            json.dumps(
                {
                    "id": manifest.id,
                    "version": manifest.version,
                    "license": manifest.license.model_dump(),
                    "checkpoint_sha256": checkpoint_hashes(path),
                },
                indent=2,
            )
        )
        return InstalledModel(manifest, path, _dir_size(path))

    def remove(self, model_id: str) -> None:
        path = self.model_dir(model_id)
        self.registry.get(model_id)  # validates the id exists
        if not path.is_dir():
            raise ModelNotFoundError(f"Model '{model_id}' is not installed.")
        shutil.rmtree(path)

    # -- provenance -------------------------------------------------------

    def checkpoint_hashes(self, model_id: str) -> dict[str, str]:
        """SHA-256 of installed checkpoint files, recorded at pull time."""
        meta = self.model_dir(model_id) / "metadata.json"
        if not meta.is_file():
            return {}
        try:
            return json.loads(meta.read_text()).get("checkpoint_sha256", {})
        except json.JSONDecodeError:
            return {}

    # -- loaded-state (ps) ----------------------------------------------

    def loaded_models(self) -> list[dict]:
        if not self.config.state_file.is_file():
            return []
        try:
            return json.loads(self.config.state_file.read_text()).get("loaded", [])
        except json.JSONDecodeError:
            return []

    def mark_loaded(self, model_id: str, device: str) -> None:
        loaded = [m for m in self.loaded_models() if m.get("model") != model_id]
        loaded.append({"model": model_id, "device": device})
        self._write_state(loaded)

    def mark_unloaded(self, model_id: str) -> None:
        self._write_state([m for m in self.loaded_models() if m.get("model") != model_id])

    def _write_state(self, loaded: list[dict]) -> None:
        self.config.state_file.write_text(json.dumps({"loaded": loaded}, indent=2))


def _dir_size(path: Path) -> int:
    return sum(f.stat().st_size for f in path.rglob("*") if f.is_file())


_WEIGHT_SUFFIXES = {".safetensors", ".bin", ".pt", ".pth", ".ckpt", ".h5"}


def checkpoint_hashes(model_dir: Path) -> dict[str, str]:
    """SHA-256 of weight files under checkpoints/. Called once at pull time."""
    import hashlib

    ckpt = model_dir / "checkpoints"
    if not ckpt.is_dir():
        return {}
    hashes = {}
    for f in sorted(ckpt.rglob("*")):
        if f.is_file() and f.suffix in _WEIGHT_SUFFIXES and ".cache" not in f.parts:
            h = hashlib.sha256()
            with f.open("rb") as fh:
                for chunk in iter(lambda: fh.read(1 << 20), b""):
                    h.update(chunk)
            hashes[str(f.relative_to(ckpt))] = h.hexdigest()
    return hashes
