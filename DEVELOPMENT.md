# Development

Notes specific to **zLMDB**: development setup, running the tests, supported runtimes, and release
versioning. The contribution workflow shared by all WAMP projects — GitHub issue first, red → green
tests, and the AI-assistance disclosure — is in [CONTRIBUTING.md](CONTRIBUTING.md).

## Reporting bugs

In addition to what CONTRIBUTING.md asks for, please include:

- the zLMDB version: `python -c "import zlmdb; print(zlmdb.__version__)"`
- the LMDB version, if relevant

## Development setup

Development is driven by [`just`](https://github.com/casey/just) and [`uv`](https://github.com/astral-sh/uv);
run `just` to list all recipes. Every recipe takes the name of a managed virtual environment:
`cpy315`, `cpy314`, `cpy313`, `cpy312` (CPython). `pypy312` (PyPy) also works but is
not in the default matrix yet — see the note under *Supported runtimes* below.

zLMDB vendors LMDB and FlatBuffers as git submodules, so clone recursively:

```bash
git clone https://github.com/crossbario/zlmdb.git
cd zlmdb
git submodule update --init --recursive
just create cpy314
just install-dev cpy314
```

## Running the tests

```bash
just test cpy314            # the test suite
just test pypy312           # the same on PyPy (manual; see note below)
just check cpy314           # formatting, typing and the other checks
```

**Supported runtimes:** CPython 3.12–3.15. PyPy 3.12 is a design target and
`just test pypy312` works locally, but CI builds and ships CPython wheels only
for now: zLMDB hard-depends on NumPy, and no released NumPy ships a PyPy 3.12
(`pp80`) wheel (NumPy 2.5 ships none; the source-build fix landed only in NumPy
`main` via [numpy/numpy#32332](https://github.com/numpy/numpy/pull/32332),
unreleased). PyPy 3.12 is re-added once NumPy 2.6 ships PyPy wheels for x86-64
and ARM64 (tracked in crossbario/autobahn-crossbar-fleet#37).

The vendored FlatBuffers runtime is kept in lock-step with Autobahn|Python's (both are used together
by Crossbar.io); change the two together.

## Code style

`ruff` enforces formatting and linting (`just check-format cpy314`); the line length is 88. Add
docstrings for public APIs, and type hints for new code (`just check-typing cpy314`).

## Documentation

The documentation is reStructuredText, built with Sphinx: `just docs cpy314`.

## Versioning

This project uses [CalVer](https://calver.org/) with PEP 440 development releases:
`YY.M.PATCH[.devN]` — for example, `26.7.1` for a stable release and `26.7.1.dev1` while in
development. Between releases the working tree always carries a `.devN` suffix.

The version is stored in two files kept in sync — `pyproject.toml` and `src/zlmdb/_version.py` — and
managed with `just`:

- `just file-version` — show the current version (from both files)
- `just bump-dev` — bump to the next dev version for the current month (`YY.M.1.dev1`)
- `just bump-next 26.7.2.dev1` — set a specific next dev version
- `just prep-release` — strip the `.devN` suffix to cut a stable release

Git tags and releases are created by maintainers only.
