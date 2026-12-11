"""Structured representation of a brain recording.

A BrainRecording is what adapters validate and consume. It deliberately keeps
the raw payload opaque (`data`) because different modalities need different
structures; format loaders normalise metadata around it.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


class BrainRecording(BaseModel):
    model_config = {"arbitrary_types_allowed": True}

    data: Any = Field(description="Raw recording payload (e.g. file path or array)")
    modality: str
    sampling_rate: float | None = None
    channel_names: list[str] = Field(default_factory=list)
    channel_types: list[str] = Field(default_factory=list)
    units: str | None = None
    source_path: Path | None = None
    source_format: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
