"""OBrian: the omni runtime for open brain foundation models."""

from importlib.metadata import PackageNotFoundError, version

from obrian.compare import BrainComparator
from obrian.core.result import BatchResult, BrainResult
from obrian.core.runtime import BrainRuntime, ModelHandle
from obrian.data.dataset import BrainDataset
from obrian.data.recording import BrainRecording
from obrian.pipeline import BrainPipeline

try:
    __version__ = version("obrian")
except PackageNotFoundError:  # running from a source checkout without install
    __version__ = "0.0.1"

__all__ = [
    "BrainRuntime",
    "ModelHandle",
    "BrainRecording",
    "BrainDataset",
    "BrainPipeline",
    "BrainComparator",
    "BrainResult",
    "BatchResult",
    "__version__",
]
