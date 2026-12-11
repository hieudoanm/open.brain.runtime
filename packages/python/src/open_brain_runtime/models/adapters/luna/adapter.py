"""LUNA adapter (braindecode port of Döner et al., NeurIPS 2025,
arXiv:2510.22257).

Topology-agnostic EEG model: learned queries cross-attend channel-wise patch
features into a fixed latent, so compute scales linearly with channels.
256 Hz (TUEG+Siena pretraining rate), patch_size 40. Base checkpoint 7M
params; weights PulpBio/LUNA, CC BY-ND 4.0.
"""

from __future__ import annotations

import numpy as np

from open_brain_runtime.models.adapters.position_base import PositionEegAdapter


class LunaAdapter(PositionEegAdapter):
    model_class_name = "LUNA"
    hf_repo = "PulpBio/LUNA"
    hf_filename = "LUNA_base.safetensors"
    init_kwargs = {
        "embed_dim": 64,
        "num_queries": 4,
        "depth": 8,
        "num_heads": 2,
        "patch_size": 40,
    }
    sfreq = 256.0
    clip_sigma = None
    upstream_name = "pulp-bio/biofoundation"

    def _positions(self, chs_info: list[dict]) -> np.ndarray | None:
        try:
            from braindecode.models.util import chs_info_positions
        except ImportError as e:
            from open_brain_runtime.core.exceptions import ModelDependencyError

            raise ModelDependencyError(
                "LUNA positions require braindecode: pip install 'open-brain-runtime[braindecode]'"
            ) from e
        pos = chs_info_positions(chs_info, "LUNA")
        if pos is None:
            return None  # model falls back to its default location template
        return np.asarray(pos, dtype=np.float32)
