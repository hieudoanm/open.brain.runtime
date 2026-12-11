"""Checkpoint downloading via Hugging Face Hub.

`huggingface_hub` is an optional dependency (`pip install open-brain-runtime[hf]`).
"""

from __future__ import annotations

import json
from pathlib import Path

from open_brain_runtime.core.exceptions import DownloadError, ModelDependencyError
from open_brain_runtime.models.manifest import Artifact, ModelManifest


def _require_hub():
    try:
        from huggingface_hub import snapshot_download
    except ImportError as e:
        raise ModelDependencyError(
            "Downloading models requires the 'hf' extra: pip install 'open-brain-runtime[hf]'"
        ) from e
    return snapshot_download


def download_artifact(artifact: Artifact, dest_dir: Path) -> Path:
    """Download one artifact into dest_dir. Returns the local path."""
    if artifact.source != "huggingface" or not artifact.repository:
        raise DownloadError(
            f"Artifact '{artifact.name}' has unsupported source "
            f"'{artifact.source}'. Only Hugging Face artifacts are supported in v0.1."
        )
    snapshot_download = _require_hub()
    dest_dir.mkdir(parents=True, exist_ok=True)
    try:
        path = Path(
            snapshot_download(
                repo_id=artifact.repository,
                revision=artifact.revision,
                local_dir=str(dest_dir),
                allow_patterns=([artifact.filename, "config.json"] if artifact.filename else None),
            )
        )
    except Exception as e:
        raise DownloadError(f"Failed to download {artifact.repository}: {e}") from e
    _write_artifact_meta(dest_dir, artifact, path)
    return path


def _write_artifact_meta(dest_dir: Path, artifact: Artifact, path: Path) -> None:
    meta = {
        "name": artifact.name,
        "source": artifact.source,
        "repository": artifact.repository,
        "revision": artifact.revision,
        "local_path": str(path),
        "files": sorted(p.name for p in path.rglob("*") if p.is_file()),
    }
    (dest_dir / f"{artifact.name}.artifact.json").write_text(json.dumps(meta, indent=2))


def download_model(manifest: ModelManifest, model_dir: Path) -> list[Path]:
    """Download all artifacts of a manifest into model_dir/checkpoints."""
    ckpt_dir = model_dir / "checkpoints"
    paths = []
    for artifact in manifest.artifacts:
        paths.append(download_artifact(artifact, ckpt_dir / artifact.name))
    return paths
