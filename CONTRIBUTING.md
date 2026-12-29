# Contributing

```bash
python3.14 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
ruff check .
```

The browser tests need Chrome 155 or newer. They fail without it; they do not skip.

- One component is one file in `src/ux_components/`, with a row in `catalog.py` or `_ports.py`.
- A component imports from `ux_compose`, never from `ux_channel`.
- `pyproject.toml` pins ux-compose at one commit. A change that needs a newer one moves the pin, on both lines, in the same pull request.
- CI installs only PyPI releases that are at least 14 days old.
- Work in a branch; never commit to `main` directly.
