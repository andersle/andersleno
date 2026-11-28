# andersleno
[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/andersle/andersleno/main?urlpath=/tree)

Binder repo for andersle.no.

## Running locally

Dependencies are managed with [uv](https://docs.astral.sh/uv/):

```bash
uv sync
uv run jupyter notebook
```

Binder installs from `requirements.txt` (with the Python version from
`runtime.txt`). After changing dependencies, regenerate it with:

```bash
uv lock --upgrade
uv export --no-hashes --no-header --no-annotate -o requirements.txt
```
