"""Execution provenance: record what ran, on what, with which inputs.

Never record recording *contents* — only metadata.
"""

from __future__ import annotations

import json
import platform
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def collect_provenance(
    *,
    model_id: str,
    model_version: str,
    checkpoint_hash: str | dict[str, str] | None,
    device: str,
    input_format: str,
    modality: str | None,
    sampling_rate: float | None,
    preprocessing: dict[str, Any] | None = None,
    inference_params: dict[str, Any] | None = None,
) -> dict[str, Any]:
    import importlib.metadata

    def _ver(pkg: str) -> str | None:
        try:
            return importlib.metadata.version(pkg)
        except importlib.metadata.PackageNotFoundError:
            return None

    return {
        "model_id": model_id,
        "model_version": model_version,
        "checkpoint_hash": checkpoint_hash,
        "runtime_version": _ver("open-brain-runtime"),
        "python_version": platform.python_version(),
        "torch_version": _ver("torch"),
        "device": device,
        "input_format": input_format,
        "modality": modality,
        "sampling_rate": sampling_rate,
        "preprocessing": preprocessing or {},
        "inference_params": inference_params or {},
        "timestamp": datetime.now(UTC).isoformat(),
    }


def write_provenance(provenance: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(provenance, indent=2))
