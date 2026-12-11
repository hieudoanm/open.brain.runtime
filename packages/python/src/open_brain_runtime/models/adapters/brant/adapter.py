"""Brant adapter (braindecode port of Zhang et al. 2023, NeurIPS).

iEEG (sEEG/ECoG) only. 250 Hz, 90 s windows, 16 channels per checkpoint.
"""

from open_brain_runtime.models.adapters import _shared as sh
from open_brain_runtime.models.adapters.braindecode_base import BraindecodeEegAdapter


class BrantAdapter(BraindecodeEegAdapter):
    model_class_name = "Brant"
    modality = "ieeg"
    channel_kind = "ieeg"
    scale_fn = staticmethod(sh.scale_p95)
    scale_name = "per-channel p95 absolute"
    upstream_name = "braindecode/brant"
