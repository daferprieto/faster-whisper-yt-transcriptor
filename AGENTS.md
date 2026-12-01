# AGENTS

Rules for any agent working in this repository.

## Python environment

Never run the system `python`, `python3`, or `pip`: the interpreter must always
come from a conda environment or from `.venv`.

1. Look for conda in this order: `conda`/`mamba` on `PATH`, `~/miniforge3`,
   `~/miniconda3`, `/opt/conda`.
2. If found, the project environment is the conda env named `ytvtrans`.
   Create it with `make env`; never install into `base`.
3. If conda is absent, use `.venv` created by `python3 -m venv .venv`, and
   install with `.venv/bin/python -m pip`.

`scripts/env.sh` resolves the interpreter and prints its path. Use it instead
of hardcoding either layout:

```sh
PY="$(scripts/env.sh)" && "$PY" -m pytest -q
```

Never commit `.venv/`, `out/`, model caches, or transcripts of private videos.

## Layout

| Path | Holds |
|---|---|
| `src/ytvtrans/` | Library and CLI |
| `tests/` | pytest suite, no network, no model download |
| `Makefile` | `env`, `test`, `doctor`, `clean` |

## Code rules

- One module, one job; one function, one job. No `utils`, `helpers`, `manager`.
- Functions under 30 lines, files under 150. Split before reaching 300.
- Inputs as arguments, outputs as return values or stdout. Errors to stderr
  as `ytvtrans: message`, exit `1` on failure, `2` on usage errors.
- Libraries stay silent. Progress and warnings go through the caller.
- No Notebooks, no `print` debugging left behind, no dead code.
- Tests never touch the network or download models: inject fakes through the
  engine's module boundary.

## Verification before reporting done

```sh
make test
```

A change that is not exercised by `make test` is not done. Report the exact
commands and their output.
