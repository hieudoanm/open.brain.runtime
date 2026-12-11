# Build Open Brain Runtime (`open.brain.runtime`)

## 1. Project vision

Build **Open Brain Runtime**, an open-source local runtime for installing, managing, loading and running brain foundation models through a consistent developer interface.

Project name: `open.brain.runtime`

Suggested Python package: `open_brain_runtime`

Suggested CLI command: `obr`

GitHub repository: `open.brain.runtime`

### Core idea

Take inspiration from Ollama.

Ollama makes working with LLMs straightforward:

- Discover models.
- Download models.
- Manage local model installations.
- Load and run models.
- Expose a local API.
- Integrate models into applications.

Open Brain Runtime should provide the equivalent experience for brain foundation models.

A neuroscience researcher should not need to understand the internal implementation of every model, manually clone multiple repositories, resolve complicated dependencies or write custom checkpoint-loading code just to perform inference.

They should be able to install a model, provide compatible brain data and obtain model outputs through a consistent interface.

### Positioning

Open Brain Runtime is NOT:

- A new brain foundation model.
- A replacement for PyTorch.
- A replacement for MNE-Python.
- A general-purpose neuroscience analysis library.
- A workflow framework that attempts to replace Nipype.
- A training framework in its initial release.

It IS:

- A local model runtime.
- A model installation and management tool.
- A unified inference interface.
- An adapter ecosystem for brain foundation models.
- A local API for applications and research workflows.

Tagline:

**Run brain foundation models locally.**

---

## 2. Design principles

Follow these principles throughout development.

1. Python-first: use Python for the entire initial implementation.
2. Model-native execution: use each model's original implementation wherever possible.
3. Consistent interface: expose a common API without pretending different models have identical capabilities.
4. Local-first: inference should work without requiring a hosted inference service.
5. Reproducibility: record model versions, checkpoint hashes, preprocessing configurations and execution metadata.
6. Extensibility: adding a new model should not require changing the runtime core.
7. Scientific correctness: never silently modify neuroscience data to make it compatible with a model.
8. Explicit compatibility: validate modalities, channel layouts, sampling rates, units and input shapes.
9. License awareness: preserve original model licences and respect restrictions on downloading and redistributing checkpoints.
10. Progressive complexity: build a working inference runtime before introducing distributed execution, fine-tuning or advanced orchestration.

---

## 3. Technology stack

Use the following technologies unless there is a compelling technical reason to deviate.

| Component           | Technology                                |
| ------------------- | ----------------------------------------- |
| Language            | Python 3.12+                              |
| Package manager     | uv                                        |
| Build backend       | Hatchling or uv-compatible standard build |
| CLI                 | Typer                                     |
| Terminal output     | Rich                                      |
| API                 | FastAPI                                   |
| Data validation     | Pydantic v2                               |
| Deep learning       | PyTorch                                   |
| Neuroscience data   | MNE-Python                                |
| Numerical computing | NumPy, SciPy                              |
| Model metadata      | JSON / YAML                               |
| HTTP client         | HTTPX                                     |
| Async operations    | asyncio                                   |
| Logging             | structlog or standard logging             |
| Testing             | pytest                                    |
| Mocking             | pytest-mock                               |
| Linting             | Ruff                                      |
| Type checking       | mypy or pyright                           |
| Documentation       | MkDocs Material                           |

Do not introduce Rust into the initial implementation.

Do not build a custom tensor engine. Use the original frameworks required by the models.

### Hardware support

Prioritise:

1. Apple Silicon: PyTorch MPS.
2. CPU fallback.
3. NVIDIA CUDA.
4. Other accelerators later.

Hardware detection must not assume that CUDA is available.

The runtime should clearly report which device is being used.

---

## 4. Proposed architecture

Implement the application as modular Python packages.

```text
open-brain-runtime/
├── pyproject.toml
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── CHANGELOG.md
├── docs/
│   ├── index.md
│   ├── getting-started.md
│   ├── installation.md
│   ├── concepts/
│   │   ├── architecture.md
│   │   ├── models.md
│   │   └── adapters.md
│   ├── models/
│   │   └── universal-brain.md
│   └── api/
├── src/
│   └── open_brain_runtime/
│       ├── __init__.py
│       ├── cli/
│       │   ├── main.py
│       │   ├── models.py
│       │   ├── runtime.py
│       │   └── server.py
│       ├── core/
│       │   ├── config.py
│       │   ├── exceptions.py
│       │   ├── registry.py
│       │   ├── model_manager.py
│       │   ├── downloader.py
│       │   ├── cache.py
│       │   ├── device.py
│       │   ├── runtime.py
│       │   └── provenance.py
│       ├── models/
│       │   ├── base.py
│       │   ├── manifest.py
│       │   ├── loader.py
│       │   └── adapters/
│       │       └── universal_brain/
│       │           ├── adapter.py
│       │           ├── config.py
│       │           └── preprocessing.py
│       ├── data/
│       │   ├── base.py
│       │   ├── recording.py
│       │   ├── formats/
│       │   │   ├── numpy.py
│       │   │   ├── fif.py
│       │   │   ├── edf.py
│       │   │   └── bids.py
│       │   └── validation.py
│       ├── inference/
│       │   ├── engine.py
│       │   ├── request.py
│       │   └── response.py
│       ├── api/
│       │   ├── app.py
│       │   ├── routes/
│       │   │   ├── health.py
│       │   │   ├── models.py
│       │   │   └── embeddings.py
│       │   └── schemas.py
│       └── sdk/
│           └── client.py
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── fixtures/
│   └── conftest.py
└── examples/
    ├── python/
    ├── cli/
    └── api/
```

Keep the initial implementation smaller if necessary. Do not create empty modules simply to match the directory tree.

---

## 5. Model abstraction

This is the most important architectural component.

Different neuroscience foundation models have different architectures, input requirements, preprocessing pipelines and outputs.

Do not assume a universal checkpoint-loading mechanism exists.

Create a model adapter contract.

Each adapter should implement:

```python
from abc import ABC, abstractmethod
from typing import Any


class BaseModelAdapter(ABC):
    @abstractmethod
    def load(self, device: str = "auto") -> None:
        """Load model weights and initialise the model."""

    @abstractmethod
    def unload(self) -> None:
        """Release model resources."""

    @abstractmethod
    def validate_input(self, data: Any) -> None:
        """Validate data against model requirements."""

    @abstractmethod
    def encode(self, data: Any, **kwargs: Any) -> Any:
        """Generate model representations."""

    @abstractmethod
    def get_info(self) -> dict[str, Any]:
        """Return model metadata and capabilities."""
```

This is a conceptual contract. Refine it based on actual model requirements.

### Required model capabilities

The runtime should distinguish capabilities such as:

- `encode`: generate neural representations.
- `classify`: perform supported classification.
- `regress`: perform supported regression.
- `reconstruct`: reconstruct supported inputs.
- `predict`: perform a supported prediction task.
- `decode`: decode supported stimulus or task information.

Do not advertise a capability simply because it is theoretically possible using a foundation model.

Only expose capabilities supported by the actual implementation and documented checkpoint.

### Important distinction

A model that produces embeddings does not automatically provide:

- Functional connectivity.
- Source reconstruction.
- Clinical predictions.
- Cognitive state interpretation.
- Statistical inference.

Those require separate methods, models or analysis pipelines.

---

## 6. Model registry and manifests

Create a model registry that describes supported models independently of their implementations.

Each model should have a manifest.

Example:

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

modalities:
  - eeg
  - meg
  - ieeg
  - fmri
  - fnirs

capabilities:
  - encode

adapter:
  module: open_brain_runtime.models.adapters.universal_brain
  class: UniversalBrainAdapter

artifacts:
  - name: checkpoint
    source: huggingface
    repository: facebook/universal-brain-base

requirements:
  python: ">=3.12"
  dependencies:
    - torch
    - numpy

license:
  code: MIT
  weights: CC-BY-NC-4.0

status: experimental
```

This is illustrative. Verify the actual model identifiers, checkpoint filenames, licence and supported modalities before publishing a real manifest.

### Registry functionality

Implement:

- Search models.
- List available models.
- Show model metadata.
- Inspect model capabilities.
- Display supported modalities.
- Display checkpoint size when known.
- Display licence information.
- Display supported hardware.
- Check installed status.
- Check model compatibility.

Support a local registry initially.

Design the registry so that remote catalogues can be added later.

Do not build a complicated distributed registry for v0.1.

---

## 7. Model installation and management

Provide an Ollama-inspired model lifecycle.

Expected commands:

```bash
obr search
obr pull universal-brain
obr list
obr show universal-brain
obr inspect universal-brain
obr rm universal-brain
obr ps
```

### Model storage

Use a predictable user data directory.

Example:

```text
~/.open-brain/
├── config.yaml
├── models/
│   ├── registry.json
│   ├── universal-brain/
│   │   ├── manifest.yaml
│   │   ├── checkpoints/
│   │   ├── metadata.json
│   │   └── provenance.json
├── cache/
├── logs/
└── environments/
```

Support:

- Download progress.
- Download resumption where supported.
- Checkpoint integrity verification.
- Model version tracking.
- Disk usage reporting.
- Safe deletion.
- Clear error messages.

Prefer official model repositories and their APIs.

Use Hugging Face Hub integration where appropriate.

Do not redistribute restricted checkpoints or silently bypass licence requirements.

---

## 8. Neuroscience data abstraction

Do not treat every neuroscience recording as a generic NumPy array.

Create a structured recording representation.

Conceptual schema:

```python
class BrainRecording:
    data: Any
    modality: str
    sampling_rate: float | None
    channel_names: list[str]
    channel_types: list[str]
    units: str | None
    events: Any | None
    metadata: dict
```

The final implementation should use appropriate Pydantic models or typed dataclasses.

### Initial input formats

Prioritise:

| Format | Priority | Integration       |
| ------ | -------- | ----------------- |
| NumPy  | P0       | NumPy             |
| FIF    | P0       | MNE-Python        |
| EDF    | P1       | MNE-Python        |
| BIDS   | P1       | MNE-BIDS / PyBIDS |
| NWB    | P2       | PyNWB             |
| NIfTI  | P2       | nibabel           |

Do not attempt to support every format in v0.1.

### Input validation

Validate:

- Modality.
- Channel names and channel types.
- Sampling rate.
- Number of channels.
- Units.
- Data dimensions.
- Missing or invalid values.
- Sensor geometry where required.
- Model-specific input shape.
- Required event or stimulus metadata.

Do not silently resample, filter, normalize or interpolate data.

If preprocessing is necessary, make it explicit and record the parameters.

---

## 9. Universal Brain adapter: first supported model

Universal Brain should be the first model integration.

Original sources to inspect:

- Repository: https://github.com/facebookresearch/universal-brain
- Model card: https://huggingface.co/facebook/universal-brain-base
- Research blog: https://aidemos.atmeta.com/universal-brain/blog/

### Required research before implementation

Inspect the original repository and model card.

Establish:

1. Exact model architecture.
2. Checkpoint format.
3. Model-loading API.
4. Input tensor structure.
5. Supported modalities in the actual checkpoint.
6. Required channel and sensor metadata.
7. Sampling requirements.
8. Preprocessing steps.
9. Expected output structure.
10. Device compatibility.
11. Model and weight licences.

Do not invent methods or API names.

Do not assume that loading a checkpoint through Hugging Face Transformers is supported.

Use the original model implementation where necessary.

### Adapter requirements

Implement:

```python
class UniversalBrainAdapter(BaseModelAdapter):
    def load(self, device: str = "auto") -> None: ...

    def unload(self) -> None: ...

    def validate_input(self, data) -> None: ...

    def encode(self, data, **kwargs): ...

    def get_info(self) -> dict: ...
```

The adapter must:

- Load the official checkpoint.
- Use the correct architecture.
- Handle device selection.
- Validate compatible inputs.
- Expose the supported embedding-generation functionality.
- Return structured outputs.
- Preserve relevant metadata.
- Report unsupported inputs clearly.

Do not claim every modality works simply because the wider research project covers that modality. Verify the actual checkpoint and its implementation.

### First working milestone

Successfully load a supported Universal Brain checkpoint and run inference on a valid sample.

The output should include:

```python
{
    "model": "universal-brain",
    "model_version": "base",
    "task": "encode",
    "embeddings": ...,
    "metadata": {"modality": "...", "device": "...", "preprocessing": {...}},
}
```

The actual tensor should remain available as a tensor or NumPy array through the Python SDK. JSON responses should serialise tensor data only when appropriate.

---

## 10. Inference engine

Create a common inference interface.

Example:

```python
from open_brain_runtime import BrainRuntime

runtime = BrainRuntime()

model = runtime.load("universal-brain")

result = model.encode(
    recording,
    modality="eeg",
)

print(result.embeddings.shape)
```

The API should eventually support:

```python
runtime.unload("universal-brain")
runtime.list_models()
runtime.get_model("universal-brain")
runtime.device_info()
```

### Runtime behaviour

Implement:

- Lazy model loading.
- Explicit model unloading.
- Loaded-model tracking.
- Device selection.
- Memory-aware error handling.
- Inference timing.
- Structured exceptions.
- Logging.
- Model execution metadata.

Do not load all installed models automatically.

Avoid keeping unnecessary model instances in memory.

---

## 11. CLI design

The CLI is a major part of the user experience.

Aim for the simplicity of Ollama.

### Commands

```bash
obr --help

obr version

obr search

obr pull universal-brain

obr list

obr show universal-brain

obr inspect universal-brain

obr run universal-brain --input recording.fif --task encode

obr ps

obr stop universal-brain

obr rm universal-brain

obr serve
```

These commands describe the intended interface. Implement only commands that have working underlying functionality.

### Example output

```text
$ obr list

NAME              VERSION    SIZE       STATUS
universal-brain   base       1.2 GB     installed
```

Do not invent checkpoint sizes. Display actual downloaded sizes.

### CLI requirements

- Human-readable output.
- Machine-readable JSON output.
- Useful error messages.
- Progress indicators.
- Exit codes.
- Consistent command naming.
- No interactive prompts in non-interactive environments unless explicitly requested.

---

## 12. Local API server

Implement a local REST API with FastAPI.

Default address:

```text
http://127.0.0.1:11435
```

Choose a configurable port.

### Initial endpoints

```text
GET  /api/version
GET  /api/health
GET  /api/models
GET  /api/models/{model_id}
POST /api/models/{model_id}/load
POST /api/models/{model_id}/unload
POST /api/encode
```

Example request:

```json
{
  "model": "universal-brain",
  "input": {
    "path": "/path/to/recording.fif",
    "format": "fif"
  },
  "modality": "eeg",
  "task": "encode"
}
```

Example response:

```json
{
  "model": "universal-brain",
  "task": "encode",
  "status": "completed",
  "output": {
    "shape": [1, 128, 768],
    "dtype": "float32"
  },
  "metadata": {
    "device": "mps",
    "duration_seconds": 1.25
  }
}
```

These dimensions and timing are illustrative only. Never return fabricated values.

The API should:

- Validate request schemas.
- Return structured errors.
- Support long-running inference safely.
- Avoid blocking the server event loop.
- Keep local-only binding as the default.
- Avoid exposing local file access to remote clients.
- Include request and execution identifiers.

Do not expose unrestricted filesystem paths or arbitrary Python execution through the API.

---

## 13. Python SDK

Provide a clean Python interface.

Example:

```python
from open_brain_runtime import BrainRuntime

runtime = BrainRuntime()

print(runtime.list_models())

model = runtime.load("universal-brain")

result = model.encode(recording)

print(result.embeddings.shape)

runtime.unload("universal-brain")
```

The SDK should hide unnecessary implementation details while retaining access to:

- Raw embeddings.
- Model metadata.
- Preprocessing metadata.
- Device information.
- Execution information.

Keep the SDK independent of the CLI.

---

## 14. Reproducibility and provenance

Scientific reproducibility is a core differentiator.

For every inference execution, record:

- Model ID.
- Model version.
- Checkpoint hash.
- Runtime version.
- Python version.
- PyTorch version.
- Hardware device.
- Input format.
- Modality.
- Sampling rate.
- Preprocessing configuration.
- Inference parameters.
- Execution timestamp.
- Output metadata.

Never record private or sensitive recording contents in logs.

Provide a way to export execution metadata as JSON.

Do not claim that metadata alone guarantees scientific reproducibility. Document other sources of variability, including hardware and numerical backend differences.

---

## 15. Testing strategy

Tests must work without downloading large checkpoints or requiring a GPU.

### Unit tests

Test:

- Model manifests.
- Registry operations.
- Model installation metadata.
- Cache handling.
- Device detection.
- Input validation.
- Adapter interface.
- Runtime lifecycle.
- Error handling.
- API schemas.

### Integration tests

Use mock models to test:

- Installation.
- Loading.
- Inference.
- Unloading.
- CLI commands.
- REST API calls.

### Real-model tests

Provide optional integration tests that require explicit user setup.

Test a genuine Universal Brain checkpoint where available.

Do not make the normal test suite depend on network access or large downloads.

---

## 16. Development phases

Implement incrementally. Every phase must produce working, tested software.

### Phase 0 — Research and technical validation

Before writing the adapter:

- Inspect Universal Brain's current source code.
- Verify its actual checkpoint loading procedure.
- Verify dependencies and Python compatibility.
- Verify the model card and licence.
- Identify a small valid sample input.
- Document the exact inference pipeline.

Deliverable: `docs/models/universal-brain.md`.

### Phase 1 — Runtime foundation

Implement:

- Python package.
- Configuration.
- Model manifest.
- Local registry.
- Model manager.
- Device detection.
- Base adapter contract.
- CLI skeleton.

Deliverable: installable package with working metadata commands.

### Phase 2 — Model lifecycle

Implement:

- Model discovery.
- Download.
- Cache.
- Checkpoint verification.
- Model listing.
- Model inspection.
- Model deletion.

Deliverable: working local model management.

### Phase 3 — Universal Brain inference

Implement:

- Official model loading.
- Universal Brain adapter.
- Input validation.
- Compatible data ingestion.
- Embedding extraction.
- Structured output.

Deliverable: real local inference.

### Phase 4 — CLI completion

Implement:

- `obr pull`
- `obr list`
- `obr show`
- `obr inspect`
- `obr run`
- `obr ps`
- `obr rm`

Deliverable: an Ollama-inspired local developer experience.

### Phase 5 — REST API and SDK

Implement:

- FastAPI server.
- Model lifecycle endpoints.
- Inference endpoint.
- Python SDK.
- API documentation.

Deliverable: integrate Open Brain Runtime into another application.

### Phase 6 — Second model adapter

Integrate a second independently implemented brain foundation model.

Evaluate whether the adapter abstraction handles a genuinely different architecture, input format and dependency set.

Do not add multiple model adapters merely to increase the number of supported models.

Deliverable: evidence that the runtime is model-agnostic.

---

## 17. Out of scope for v0.1

Do not implement these prematurely:

- Model training.
- Fine-tuning.
- Distributed inference.
- Cloud-hosted model serving.
- Multi-user authentication.
- Model quantisation.
- Custom GPU kernels.
- Custom tensor engine.
- Full neuroscience preprocessing pipelines.
- Functional connectivity analysis.
- Source reconstruction.
- Clinical prediction workflows.
- Agent orchestration.
- LangChain integration.
- MCP server.
- Workflow graph engine.
- Model marketplace.

Design for future integration, but do not implement these before the core runtime works.

---

## 18. Definition of done

The first meaningful release should satisfy all of the following:

1. The project installs through `uv`.
2. The `obr` command works.
3. The user can inspect available model metadata.
4. The user can download and manage an officially available model checkpoint.
5. The user can load a supported model locally.
6. The user can supply compatible neuroscience data.
7. The user can generate embeddings using the actual model implementation.
8. The runtime supports CPU and Apple Silicon MPS where the model permits.
9. The runtime reports unsupported data clearly.
10. The REST API can expose model information and inference.
11. The Python SDK works.
12. Automated tests pass without network access.
13. Documentation includes a complete working example.
14. Model licences and provenance are preserved.

A successful demonstration should look like:

```bash
uv tool install open-brain-runtime

obr pull universal-brain

obr list

obr show universal-brain

obr run universal-brain \
    --input ./recording.fif \
    --modality eeg \
    --task encode
```

The command should produce real model output, not mocked embeddings.

---

## 19. Instructions to the coding agent

Work directly in the project repository.

First inspect:

- Existing files.
- Existing implementation.
- Git history.
- Existing dependencies.
- Original Universal Brain source code.
- Relevant model documentation.

Do not overwrite existing working functionality without understanding it.

Then:

1. Write a short technical assessment.
2. Identify architectural risks.
3. Create an implementation plan.
4. Implement Phase 0 and Phase 1.
5. Run tests and static checks.
6. Continue with the next phase only when the preceding phase is functional.

Do not stop after producing a design document.

Make real code changes.

Do not fabricate model APIs, checkpoint names, supported modalities, output dimensions or benchmark results.

When upstream dependencies are unavailable, isolate the integration behind a clear interface and report exactly what remains unverified.

Keep the project small, modular, typed and well documented.

Prefer working functionality over excessive abstractions.

**The ultimate goal: make running brain foundation models as straightforward as running LLMs with Ollama.**
