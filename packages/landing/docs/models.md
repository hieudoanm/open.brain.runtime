Models are declared, not coded into the runtime: a YAML manifest plus a
thin adapter class. Browse the live catalog on the
[models page](/models/).

## The registry

Twelve manifests ship inside the package at
`open_brain_runtime/manifests/*.yaml` (force-included in the wheel).
`Registry` loads them at startup — discovery needs no network. `obr search`
filters by id, name, description or modality.

## Manifest schema

Parsed into `ModelManifest` (pydantic). Example — `universal-brain.yaml`:

```yaml
id: universal-brain
name: Universal Brain
version: base
provider: facebookresearch
source:
  repository: https://github.com/facebookresearch/universal-brain
  model_hub: https://huggingface.co/facebook/universal-brain-base
architecture:
  framework: pytorch
  params_encoder: 85_000_000
modalities: [eeg, meg, ieeg, fnirs, fmri]
capabilities: [encode]
adapter:
  module: open_brain_runtime.models.adapters.universal_brain.adapter
  class: UniversalBrainAdapter
artifacts:
  - name: checkpoint
    source: huggingface          # huggingface | url | local
    repository: facebook/universal-brain-base
requirements:
  python: ">=3.12"
  dependencies: [...]
license:
  code: MIT
  weights: CC-BY-NC-4.0
supported_devices: [cpu, mps, cuda]
status: experimental             # stable | experimental | deprecated
```

Fields: `artifacts[].revision`/`filename` pin checkpoints; `adapter` points
at the Python class; `status` surfaces in `obr search` and the API.

## Adapters

Every model implements `BaseModelAdapter`:

```python
class BaseModelAdapter(ABC):
    manifest: ModelManifest       # injected by the loader

    def load(self, device="auto") -> None     # weights + init
    def unload(self) -> None                  # release resources
    def validate_input(self, data, modality=None) -> None
        # raise ValidationError — never silently fix input
    def encode(self, data, **kwargs) -> Any   # embeddings/tokens
    def get_info(self) -> dict                # architecture details
```

Adapters wrap the model's *original* implementation — no silent resampling,
filtering or data modification. The braindecode-family EEG/iEEG models
share `BraindecodeEegAdapter`: subclasses declare only model constants;
channel selection, resampling, scaling and windowing live in
`adapters/_shared.py`.

## Adding a model

1. Drop a manifest in `manifests/<id>.yaml` following the schema above.
2. Write an adapter at `models/adapters/<id>/adapter.py` implementing
   `BaseModelAdapter`.
3. If it needs heavy deps, add a pip extra in `pyproject.toml` and raise
   `ModelDependencyError` naming it when missing.
4. Keep the hatch `force-include` mapping in sync so the manifest ships in
   the wheel.

No core changes are needed — the CLI, SDK and API pick it up automatically.

## Model catalog

| Model | Modalities | Params | Weights licence | Extra |
| ----- | ---------- | ------ | --------------- | ----- |
| `universal-brain` | eeg meg ieeg fmri fnirs | 85M | CC-BY-NC-4.0 | `[universal-brain]` |
| `brainof` | eeg meg fmri | 47.5M | CC-BY-NC-4.0 | `[brainof]` |
| `brainomni` | eeg | — | MIT | `[braindecode]` |
| `labram` | eeg | 5.8M | BSD-3-Clause | `[braindecode]` |
| `cbramod` | eeg | 4.9M | BSD-3-Clause | `[braindecode]` |
| `biot` | eeg | 3.4M | BSD-3-Clause | `[braindecode]` |
| `bendr` | eeg | — | BSD-3-Clause | `[braindecode]` |
| `brainbert` | ieeg | — | unstated-on-hf-card | `[braindecode]` |
| `brant` | ieeg | 508M | Apache-2.0 | `[braindecode]` |
| `brainlm` | fmri | 111M | CC-BY-NC-ND-4.0 | `[brainlm]` |
| `reve` | eeg | 69M | REVE Responsible Use v1.0 | `[braindecode]` |
| `luna` | eeg | 7M | CC-BY-ND-4.0 | `[braindecode]` |

Details, descriptions and Hugging Face links per model: [/models](/models/).
Licences: check each manifest's `license.weights` — universal-brain and
brainof weights are non-commercial (CC-BY-NC-4.0), brainlm is
CC-BY-NC-ND-4.0, luna is CC-BY-ND-4.0, and reve uses its own
Responsible Use License.
