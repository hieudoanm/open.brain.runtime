Two surfaces: `BrainRuntime` runs models in-process and returns real
tensors; `BrainClient` is a thin httpx wrapper over the REST API that
returns metadata + output shape/dtype only.

## Install

```bash
# in-process inference — add to your project
uv add 'open-brain-runtime[hf,models,braindecode] @ https://github.com/hieudoanm/open.brain.runtime/releases/download/latest/open_brain_runtime.tar.gz'

# REST client
uv add 'open-brain-runtime[sdk] @ https://github.com/hieudoanm/open.brain.runtime/releases/download/latest/open_brain_runtime.tar.gz'
```

## BrainRuntime

```python
from open_brain_runtime import BrainRuntime

runtime = BrainRuntime()          # optional: BrainRuntime(Config(root=...))
runtime.device_info()             # -> DeviceInfo (resolved: cpu|mps|cuda)
runtime.list_models()             # -> list[ModelManifest]
runtime.get_model("biot")         # -> ModelManifest (raises if unknown)

handle = runtime.load("biot", device="auto")  # -> ModelHandle
runtime.loaded_ids()              # -> ["biot", ...]
runtime.unload("biot")
```

- `load()` is idempotent — loading an already-loaded model returns the same
  handle.
- `load()` requires the model pulled (`obr pull`) and raises
  `ModelNotInstalledError` otherwise.
- Device resolution order: `cuda` > `mps` > `cpu`; the manifest's
  `supported_devices` is enforced.
- Loaded state is shared with the CLI and REST server through
  `runtime-state.json` — `obr ps` sees SDK loads.

## ModelHandle & encode

```python
from open_brain_runtime.data.formats import load_recording

recording = load_recording("rec.fif", modality="eeg")
result = handle.encode(recording, channels=["Fp1", "Fp2"])

# result keys:
#   model, model_version, task, output, metadata, provenance
print(result["output"]["shape"], result["output"]["dtype"])
print(result["metadata"])   # {modality, device, duration_seconds}
print(result["provenance"]) # reproducibility record
```

`encode()` validates capability and modality against the manifest before
calling the adapter — mismatches raise `UnsupportedCapabilityError` /
`ValidationError`, never silent coercion. Extra kwargs (e.g. `channels`)
pass through to the adapter and are recorded in
`provenance.inference_params`.

Adapters may return either a raw tensor or a dict with
`tokens`/`shape`/`dtype` — both are supported by the REST layer's
tensor-metadata serializer.

## BrainClient

Requires a running server: `obr serve` (default `http://127.0.0.1:11435`,
600s timeout).

```python
from open_brain_runtime.sdk import BrainClient

with BrainClient("http://127.0.0.1:11435") as c:
    c.version()                        # {"version": "..."}
    c.health()                         # {"status": "ok", "loaded": [...]}
    c.list_models()                    # manifest summaries + installed flag
    c.get_model("biot")
    c.load("biot", device="auto")      # {"model", "device"}
    out = c.encode("biot", "rec.fif", modality="eeg",
                   channels=["Fp1", "Fp2"])
    c.unload("biot")
```

`encode()` signature: `(model, path, modality=None, **params)` — extra
params land in the request's `params` dict. Responses raise
`httpx.HTTPStatusError` on 4xx/5xx; the API maps `OpenBrainError` to 400 and
unknown models to 404 — see [REST API](/docs/api/).

## Errors

All runtime errors derive from `OpenBrainError`. The full table is on the
[errors page](/docs/errors/); the ones you'll hit most:

| Error | When |
| ----- | ---- |
| `ModelNotFoundError` | Unknown model id |
| `ModelNotInstalledError` | Registry knows it, checkpoint not pulled |
| `NotLoadedError` | unload/encode before load |
| `ValidationError` | Bad modality, channels, input shape or format |
| `ModelDependencyError` | Missing pip extra (message names it) |
