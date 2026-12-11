"""Typed inference results.

``BrainResult`` wraps the canonical result dict produced by
``ModelHandle.encode``. It implements ``collections.abc.Mapping`` so existing
``result["output"]`` / ``result.get("provenance")`` code keeps working while
new code can use typed attributes.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import numpy as np

_RESULT_KEYS = ("model", "model_version", "task", "output", "metadata", "provenance")


def _is_array_like(value: Any) -> bool:
    if value is None or isinstance(value, (str, bytes, bool, int, float)):
        return False
    if hasattr(value, "detach"):  # torch tensor
        return True
    try:
        import numpy as np
    except ImportError:
        return False
    return isinstance(value, np.ndarray)


def _to_numpy(value: Any) -> np.ndarray:
    if hasattr(value, "detach"):
        value = value.detach().cpu()
    import numpy as np

    return np.asarray(value)


class BrainResult(Mapping):
    """Typed view over one encode result.

    Mapping access (``result["output"]``, ``result.get(...)``, ``dict(result)``)
    is preserved for backward compatibility.
    """

    __slots__ = ("_data",)

    def __init__(
        self,
        *,
        model: str,
        model_version: str,
        task: str,
        output: Any,
        metadata: dict[str, Any],
        provenance: dict[str, Any] | None,
    ) -> None:
        self._data = {
            "model": model,
            "model_version": model_version,
            "task": task,
            "output": output,
            "metadata": metadata,
            "provenance": provenance,
        }

    # -- Mapping compatibility ------------------------------------------------

    def __getitem__(self, key: str) -> Any:
        return self._data[key]

    def __iter__(self):
        return iter(self._data)

    def __len__(self) -> int:
        return len(self._data)

    # -- typed accessors --------------------------------------------------------

    @property
    def model(self) -> str:
        return self._data["model"]

    @property
    def model_version(self) -> str:
        return self._data["model_version"]

    @property
    def task(self) -> str:
        return self._data["task"]

    @property
    def output(self) -> Any:
        return self._data["output"]

    @property
    def metadata(self) -> dict[str, Any]:
        return self._data["metadata"]

    @property
    def provenance(self) -> dict[str, Any] | None:
        return self._data["provenance"]

    @property
    def duration_seconds(self) -> float | None:
        value = self.metadata.get("duration_seconds")
        return float(value) if value is not None else None

    def _output_dict(self) -> dict[str, Any]:
        return self.output if isinstance(self.output, dict) else {}

    @property
    def embeddings(self) -> Any:
        """``output["embeddings"]`` when the adapter produced one, else None."""
        return self._output_dict().get("embeddings")

    @property
    def tokens(self) -> Any:
        """``output["tokens"]`` when the adapter produced token ids, else None."""
        return self._output_dict().get("tokens")

    @property
    def output_shape(self) -> list[int] | None:
        out = self._output_dict()
        if out.get("shape") is not None:
            return list(out["shape"])
        for key in ("embeddings", "tokens"):
            value = out.get(key)
            shape = getattr(value, "shape", None)
            if shape is not None:
                return list(shape)
        return None

    @property
    def output_dtype(self) -> str | None:
        out = self._output_dict()
        if out.get("dtype") is not None:
            return str(out["dtype"])
        for key in ("embeddings", "tokens"):
            value = out.get(key)
            dtype = getattr(value, "dtype", None)
            if dtype is not None:
                return str(dtype)
        return None

    # -- export ------------------------------------------------------------------

    def to_dict(self) -> dict[str, Any]:
        """Canonical dict form. ``output`` may contain tensors/arrays."""
        return dict(self._data)

    def to_json(self) -> str:
        """JSON-safe projection: array/tensor outputs become shape+dtype
        descriptors; scalars and metadata are preserved verbatim."""

        def _default(value: Any) -> Any:
            if _is_array_like(value):
                arr = _to_numpy(value)
                return {"__array__": True, "shape": list(arr.shape), "dtype": str(arr.dtype)}
            return str(value)

        return json.dumps(self.to_dict(), default=_default, indent=2)

    def save(self, path: str | Path) -> Path:
        """Export all array outputs to ``.npz`` (dtype- and shape-preserving).

        Non-array output entries are skipped. Torch tensors are moved to CPU
        first. Raises ``ResultSerializationError`` when there is nothing
        array-like to save.
        """
        from obrian.core.exceptions import ResultSerializationError

        out_path = Path(path)
        if out_path.suffix != ".npz":
            out_path = out_path.with_suffix(out_path.suffix + ".npz")
        arrays: dict[str, np.ndarray] = {}
        for key, value in self._output_dict().items():
            if _is_array_like(value):
                arrays[key] = _to_numpy(value)
        if not arrays:
            raise ResultSerializationError(
                f"Result from '{self.model}' has no array outputs to save."
            )
        out_path.parent.mkdir(parents=True, exist_ok=True)
        import numpy as np

        tmp = out_path.with_name(out_path.name + ".tmp")
        try:
            with tmp.open("wb") as fh:
                np.savez(fh, **arrays)
            tmp.replace(out_path)
        finally:
            tmp.unlink(missing_ok=True)
        return out_path

    def save_metadata(self, path: str | Path) -> Path:
        """Write provenance (or metadata when provenance is absent) as JSON."""
        from obrian.core.exceptions import ResultSerializationError
        from obrian.core.provenance import write_provenance

        payload = self.provenance if self.provenance is not None else {"metadata": self.metadata}
        try:
            json.dumps(payload)
        except (TypeError, ValueError) as e:
            raise ResultSerializationError(f"Result metadata is not JSON-serialisable: {e}") from e
        out = Path(path)
        write_provenance(payload, out)
        return out


# -- batch ---------------------------------------------------------------------


@dataclass
class BatchFailure:
    """One failed recording inside a batch."""

    index: int
    error_type: str
    message: str
    recording: str | None = None  # source_path when available


@dataclass
class BatchResult:
    """Outcome of ``ModelHandle.encode_batch``.

    ``results`` is aligned with the input order; failed positions are None.
    """

    results: list[BrainResult | None]
    failures: list[BatchFailure] = field(default_factory=list)
    duration_seconds: float = 0.0

    @property
    def total(self) -> int:
        return len(self.results)

    @property
    def succeeded(self) -> int:
        return sum(1 for r in self.results if r is not None)

    @property
    def failed(self) -> int:
        return len(self.failures)

    @property
    def successes(self) -> list[BrainResult]:
        return [r for r in self.results if r is not None]

    def to_dict(self) -> dict[str, Any]:
        return {
            "total": self.total,
            "succeeded": self.succeeded,
            "failed": self.failed,
            "duration_seconds": self.duration_seconds,
            "failures": [
                {"index": f.index, "error_type": f.error_type, "message": f.message}
                for f in self.failures
            ],
        }
