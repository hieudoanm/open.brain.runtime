# OBrian SDK

The Python SDK covers the whole local inference loop: recordings in, typed results out — in-process or through a remote server.

```python
from obrian import (
    BrainRuntime,
    BrainRecording,
    BrainDataset,
    BrainPipeline,
    BrainComparator,
    BrainResult,
    BatchResult,
)
```

Remote access lives under `obrian.sdk`:

```python
from obrian.sdk import BrainClient, AsyncBrainClient
```

---

## BrainRecording

The canonical in-memory representation of one recording. The payload stays opaque (`data` may be an ndarray or a file path); channel metadata, units, source info and provenance-adjacent metadata live alongside it.

### Constructors

```python
rec = BrainRecording.from_file("subject01.edf", modality="eeg")
rec = BrainRecording.from_array(
    data,  # np.ndarray, (channels, times) or (…, ch, times)
    modality="eeg",
    sampling_rate=256,
    channel_names=["Fp1", "Fp2"],
    channel_types=["eeg", "eeg"],  # optional
    channel_units=["V", "V"],  # optional
)
rec = BrainRecording.from_mne(raw)  # MNE Raw -> array-backed recording
```

`from_array` requires an explicit `sampling_rate` — the SDK never guesses rates or units. `from_mne` auto-detects modality from MNE channel types and rejects conflicting overrides.

### Inspection

```python
rec.info()  # dict: modality, rates, counts, duration, channels, source
rec.validate()  # raises on structural problems; returns self
rec.n_channels  # int | None  (None when not derivable — never guessed)
rec.n_samples  # int | None
rec.duration  # seconds | None
rec.sampling_rate
rec.modality
```

### Transformations

Return **new** recordings; the original is never mutated. Every operation is appended to `metadata["operations"]` so it shows up in provenance.

```python
sub = rec.select_channels(["Fp1", "Fp2"])
win = sub.crop(start=10.0, stop=40.0)
low = win.resample(128)
```

Transformations require **array-backed** data — file-backed recordings raise a clear error (materialise via MNE/numpy first). No filtering or normalisation is ever applied implicitly; resampling uses `scipy.signal.resample` and records from/to rates.

---

## BrainResult

`handle.encode()` returns a `BrainResult` — a typed, `Mapping`-compatible view over the canonical result dict, so `result["output"]` keeps working:

```python
result = model.encode(rec)

result.model  # "biot-six-datasets"
result.model_version
result.task  # "encode"
result.output  # adapter-native output (dict of arrays/tensors)
result.metadata  # modality, device, duration_seconds
result.provenance  # full provenance dict
result.duration_seconds

result.embeddings  # output["embeddings"] or None — never assumed
result.tokens  # output["tokens"] or None
result.output_shape
result.output_dtype
```

### Export

```python
result.save("embeddings.npz")  # all array outputs, dtype/shape preserved
result.save_metadata("provenance.json")  # provenance (or metadata) as JSON
result.to_dict()  # canonical dict (may hold tensors)
result.to_json()  # JSON-safe: arrays -> shape/dtype descriptors
```

`save()` moves torch tensors to CPU and writes `.npz` atomically. Tensors on GPU are handled; there is no pickle/unsafe deserialisation anywhere.

---

## ModelHandle

```python
with runtime.load("biot-six-datasets", device="auto") as model:
    result = model.encode(rec)
# model unloaded here — unless another `with` still holds it
```

Ownership rule: a `with` block unloads on exit only when it is the last active context for that model. Plain `runtime.load()` without `with` keeps the model loaded until `runtime.unload()`/`runtime.close()` — or `handle.unload()`, which updates the runtime registry too.

Introspection:

```python
model.info()  # manifest facts + live device
model.capabilities()  # e.g. ["encode"]
model.supported_modalities()  # e.g. ["eeg"]
model.device_info()  # resolved DeviceInfo
model.is_loaded
model.manifest  # full ModelManifest
```

### Batch inference

```python
batch = model.encode_batch(
    recordings,  # any iterable of BrainRecording — consumed lazily
    continue_on_error=True,  # default False: first failure raises
    on_progress=lambda done, total, result: print(f"{done}/{total}"),
)
# `total` in on_progress is None for iterables without len()

batch.total  # len(results)
batch.succeeded / batch.failed
batch.results  # list[BrainResult | None], input order
batch.failures  # list[BatchFailure]: index, error_type, message
batch.duration_seconds
```

Execution is **sequential** — recordings may differ in channels, rate and duration; nothing is stacked. Each result keeps its own provenance.

---

## BrainDataset

Lazy collection — entries hold paths + sidecar metadata, recordings load on access:

```python
ds = BrainDataset.from_directory("./recordings", recursive=True)
ds = BrainDataset.from_files(["a.edf", "b.edf"], ids=["a", "b"])

len(ds)  # 2
ds[0]  # BrainRecording (parsed now)
ds.entries  # metadata only — no data loaded
ds.recordings  # eager list (avoid for large datasets)
ds.metadata  # counts, modalities, subjects, skipped files
ds.filter(modality="eeg", subject="sub-01", session="ses-01")
ds.validate()  # per-file load report, never raises
```

**Sidecars**: `<file>.json` may carry `subject`, `session`, `labels`, `metadata` plus the channel keys the NumPy loader understands. Subject and session are _never_ inferred from filenames.

---

## BrainPipeline

One-call runs over files, recordings or datasets:

```python
pipe = BrainPipeline(runtime, model="biot-six-datasets", device="auto", output_dir="./outputs")

result = pipe.run("subject01.edf", modality="eeg")  # -> BrainResult
batch = pipe.run(dataset)  # -> BatchResult
```

Dataset runs use `encode_batch(continue_on_error=True)` and write `<id>.npz` + `<id>.provenance.json` per recording into `output_dir`. No preprocessing is added — the pipeline only orchestrates load → encode → optional export.

---

## BrainComparator

Run several models over one recording and compare _facts_ — never similarity (outputs are not assumed comparable across models):

```python
comp = BrainComparator(runtime)
cmp = comp.run(["biot-six-datasets", "labram", "eegpt"], recording, device="cpu")

cmp.summary()  # per-model: status, shape, dtype, duration, device
cmp.results  # list[ModelRun]
cmp.to_dict()
cmp.save("./comparison/")  # comparison.json + per-model npz/provenance
```

Each model runs in its own `with runtime.load(...)` block — unloaded after use, failures isolated per model. Missing models/dependencies are reported as `status="error"` rows, not crashes.

---

## Remote client

```python
with BrainClient("http://127.0.0.1:11435", timeout=600, api_key="...") as c:
    c.health()  # {"status", "loaded": [...]}
    c.list_models()
    c.get_model("biot-six-datasets")
    c.load("biot-six-datasets", device="auto")
    c.unload("biot-six-datasets")
    c.encode("biot-six-datasets", "/server/path/rec.edf", modality="eeg")
```

- `encode` takes a **server-local path** — files are not uploaded.
- Every response is status-checked: HTTP errors raise `RemoteAPIError` (with `status_code` + `request_id`), connection failures raise `RemoteConnectionError`.
- `AsyncBrainClient` mirrors the same methods with `await`.

---

## Errors

```
OpenBrainError
├── RecordingError
│   ├── RecordingFormatError
│   └── RecordingValidationError      (also a ValidationError)
├── ValidationError
├── ModelExecutionError               (wraps adapter failures, keeps __cause__)
│   └── BatchExecutionError
├── PipelineError
├── ComparatorError
├── ResultSerializationError
├── RemoteConnectionError
└── RemoteAPIError                    (.status_code, .request_id)
    └── JobNotFoundError              (reserved — no job endpoints yet)
```

All exceptions derive from `obrian.core.exceptions.OpenBrainError` and are importable from there.

## Lifecycle

```python
with BrainRuntime() as rt:  # close() unloads every model on exit
    ...
rt.loaded_ids()  # currently loaded model ids
rt.get_loaded("biot-six-datasets")
rt.close()  # == rt.shutdown()
```

## Not implemented (yet)

- Remote batch/jobs endpoints and file upload — the REST API has no job lifecycle; the client does not fake one.
- Parallel batch inference — sequential is the reliable default.
- BIDS-aware dataset parsing — `BrainDataset` is format-agnostic; sidecars cover subject/session/labels.
