# AGENTS.md — open.brain.runtime

`obr` — run brain foundation models locally (the Ollama experience for EEG,
MEG, iEEG, fMRI and fNIRS). Monorepo: Python CLI/SDK/REST package plus a
Next.js landing site deployed to GitHub Pages.

## Structure

- `packages/python` — `open-brain-runtime` uv project: `obr` CLI (typer) +
  `open_brain_runtime` package (registry, model lifecycle, data formats,
  adapters, REST API via FastAPI, in-process `BrainRuntime`, `BrainClient`
  SDK under the `sdk` extra). Own README/pyproject/docs/tests — see
  `packages/python/README.md`.
- `packages/landing` — Next.js 16 static-export site (own AGENTS.md);
  `/`, `/downloads`, `/models`, `/docs` → GitHub Pages at
  `https://hieudoanm.github.io/open.brain.runtime/` (`basePath:
  "/open.brain.runtime"`).

## Commands

```bash
cd packages/python
uv sync --extra dev
uv run pytest --cov=open_brain_runtime --cov-report=term-missing --cov-fail-under=80
                                 # unit tests + coverage (adapters/vendor omitted)
uv run ruff check .    # lint (line-length 100, py312)
uv run ruff format .   # format

# JS workspace (pnpm — packages/landing only; cli is Python)
pnpm install                                    # root; generates pnpm-lock.yaml
pnpm --filter @open.brain.runtime/landing run lint
pnpm --filter @open.brain.runtime/landing run typecheck
pnpm --filter @open.brain.runtime/landing run test           # vitest
pnpm --filter @open.brain.runtime/landing run test:coverage  # 80% thresholds
pnpm --filter @open.brain.runtime/landing run build   # → packages/landing/out/
```

## Conventions

- Python ≥ 3.12; dependency versions unpinned ranges in `pyproject.toml`,
  `uv.lock` is the lockfile — regenerate with `uv lock` after dep changes.
- Optional features live in `[project.optional-dependencies]` (`hf`, `models`,
  `serve`, `sdk`, `universal-brain`, `brainlm`, `dev`) — heavy deps (torch, mne) stay
  out of the base install.
- Model adapters live in `src/open_brain_runtime/models/adapters/<name>/`;
  manifests in `src/open_brain_runtime/manifests/*.yaml` are force-included
  into the wheel — keep the hatch `force-include` mapping in sync.
- Landing: `output: "export"` must stay; `basePath`/`assetPrefix` are
  `/open.brain.runtime` in production only.
- Diagnostics/tests: pytest unit tests under `packages/python/tests/unit`.

## Validation

- `uv run pytest --cov … --cov-fail-under=80` (≥80% outside
  `models/adapters/`+`vendor/`) + `uv run ruff check .` clean in `packages/python`.
- `pnpm run lint`/`typecheck`/`build` clean in `packages/landing`.
- mypy is in dev deps but not clean repo-wide (missing stubs for yaml/mne/
  scipy, a few real errors) — do not add it to CI until fixed.

## Known limits

- 12 model adapters; fNIRS needs SNIRF input and fMRI needs CIFTI —
  both untested upstream. `reve`/`luna` require MNE files (electrode
  positions from the header).
