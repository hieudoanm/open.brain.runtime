# 00 — Overview

Product vision and scope for `open.brain.runtime` (`obr`).

- **What it is:** a local runtime for brain foundation models — a model
  registry (YAML manifests), a pull/run lifecycle, per-model adapters that
  wrap each model's original implementation, a `obr` CLI, a local FastAPI
  server and a Python SDK — plus a static landing site.
- **Why it exists:** running a brain foundation model today means cloning
  repos, resolving bespoke dependencies and writing custom checkpoint code.
  `obr` gives one consistent interface: discover → pull → run → serve.
- **Surfaces:** `packages/python` (`open-brain-runtime` package, `obr` binary),
  `packages/landing` (Next.js site → GitHub Pages).
- **Scope boundary:** inference runtime only. Not a training framework, not
  an analysis library, not a replacement for PyTorch/MNE. Model-native
  execution: adapters wrap upstream implementations; preprocessing is
  explicit and recorded, never silent.
- **Current model set:** `universal-brain` (Meta; EEG/MEG/iEEG/fMRI/fNIRS)
  and five braindecode-family EEG models (`bendr`, `biot`, `brainbert`,
  `brant`, `cbramod`). All `status: experimental`.
