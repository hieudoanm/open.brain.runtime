"""Compute device detection.

Priority: CUDA > MPS > CPU. torch is an optional dependency — when it is not
installed we can only report CPU.
"""

from __future__ import annotations

from dataclasses import dataclass

from open_brain_runtime.core.exceptions import DeviceError


@dataclass
class DeviceInfo:
    requested: str
    resolved: str
    available: list[str]
    backend: str  # "torch" or "none"


def _torch_devices() -> list[str]:
    try:
        import torch
    except ImportError:
        return []
    devices = ["cpu"]
    if torch.cuda.is_available():
        devices.insert(0, "cuda")
    if getattr(torch.backends, "mps", None) is not None and torch.backends.mps.is_available():
        devices.insert(0, "mps")
    return devices


def detect_device(preferred: str = "auto") -> DeviceInfo:
    """Resolve a device request to a concrete device string."""
    available = _torch_devices() or ["cpu"]
    if preferred == "auto":
        resolved = available[0]
    elif preferred in available:
        resolved = preferred
    elif preferred == "cuda" and "cuda" in available:
        resolved = "cuda"
    else:
        raise DeviceError(
            f"Device '{preferred}' is not available. Available: {', '.join(available)}"
        )
    backend = "torch" if available != ["cpu"] or _torch_installed() else "none"
    return DeviceInfo(requested=preferred, resolved=resolved, available=available, backend=backend)


def _torch_installed() -> bool:
    try:
        import torch  # noqa: F401
    except ImportError:
        return False
    return True
