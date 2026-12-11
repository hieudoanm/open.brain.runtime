"""BENDR adapter (braindecode port, arXiv:2105.11233).

EEG only. Checkpoint: 20 channels, 250 Hz, 4 s windows (1000 samples).
"""

from open_brain_runtime.models.adapters import _shared as sh
from open_brain_runtime.models.adapters.braindecode_base import BraindecodeEegAdapter


class BendrAdapter(BraindecodeEegAdapter):
    model_class_name = "BENDR"
    scale_fn = staticmethod(sh.scale_minmax)
    scale_name = "per-channel min-max to [-1, 1] (OpenEEGBench BENDR norm)"
    upstream_name = "braindecode/bendr"
