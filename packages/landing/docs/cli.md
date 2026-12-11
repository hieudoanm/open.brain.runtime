`obr` is the primary interface. Commands print human tables by default;
registry-facing commands accept `--json` for machine-readable output.

## Conventions

- Runtime errors print `error: …` to stderr and exit **1**; usage errors
  exit **2**.
- `--json` output goes to stdout as JSON — safe to pipe.
- All state lives under `~/.open-brain/` — see
  [configuration](/docs/config/).

## `obr version`

Print the package version.

```bash
$ obr version
open-brain-runtime 0.0.1
```

## `obr search [query]`

| Flag | Default | Description |
| ---- | ------- | ----------- |
| `query` (arg) | — | Filter by name, id or modality |
| `--json` | false | Machine-readable manifest list |

Prints a table of NAME / VERSION / MODALITIES / CAPABILITIES / STATUS /
LICENSE. `--json` emits the full manifest objects.

```bash
$ obr search eeg
NAME            VERSION  MODALITIES  CAPABILITIES  STATUS        LICENSE
biot            …        eeg         encode        experimental  …
```

## `obr pull <id>`

Download a model's artifacts into
`~/.open-brain/models/<id>/checkpoints/` and write `manifest.yaml` +
`metadata.json` (licence + checkpoint SHA-256 hashes). Fails with
`AlreadyInstalledError` if the model is already installed — `obr rm` first.

```bash
$ obr pull universal-brain
pulled universal-brain (340.2 MB) -> ~/.open-brain/models/universal-brain
```

## `obr list`

Installed models only (NAME / VERSION / SIZE / STATUS). `--json` emits
`{id, version, size_bytes}` entries.

## `obr show <id>`

Manifest metadata from the registry: name, version, provider, modalities,
capabilities, status, licence (code + weights), supported devices, an
installed flag, and the description. `--json` dumps the full
[manifest schema](/docs/models/#manifest-schema).

## `obr inspect <id>`

Loads the model and prints the adapter's `get_info()` dict — architecture
details, preprocessing constants, checkpoint paths. Requires the model
installed plus its extras (e.g. `[models]`, `[braindecode]`). The model is
unloaded afterwards.

## `obr run <id>`

| Flag | Default | Description |
| ---- | ------- | ----------- |
| `-i, --input` | required | Recording file (.fif, .edf, .npy, …) |
| `-m, --modality` | auto | Override the recording's modality |
| `-t, --task` | `encode` | Only `encode` exists in v0.1 |
| `-d, --device` | `auto` | `cpu` \| `mps` \| `cuda` \| `auto` |
| `-c, --channels` | — | Comma-separated channel names to select (explicit, never automatic) |
| `--json` | false | Emit `{model, task, metadata}` with shape/dtype |

```bash
$ obr run biot -i rec.fif -m eeg -c Fp1,Fp2,Fpz -d mps
encoded biot with eeg
  device: mps
  shape:  [1, 3, 160]
  dtype:  float32
```

## `obr ps`

Models currently loaded in this process (NAME / DEVICE). `--json` emits the
raw state entries. Shares state with the REST server via
`runtime-state.json`.

## `obr rm <id>`

Delete an installed model and its checkpoints. Prompts for confirmation
unless `-y/--yes` is passed.

## `obr serve`

| Flag | Default | Description |
| ---- | ------- | ----------- |
| `--host` | `127.0.0.1` | Bind address — keep it local |
| `--port`, `-p` | `11435` | Port |

Starts the FastAPI server (requires the `[serve]` extra). See
[REST API](/docs/api/) for endpoints.
