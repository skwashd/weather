# Agents

See [README.md](README.md) for project overview and usage instructions.

## Project Structure

- `weather.py` — single-module application, entry point is the `main()` function
- `pyproject.toml` — project metadata, dev dependencies, and ruff configuration

## Running and Testing

```bash
uv run weather.py          # run the app
uv run ruff check .        # lint
uv run ruff format --check . # format check
uv run ty check            # type check
```

`uv run` automatically includes the `dev` dependency group (ruff, ty), so no `--group` flag is needed.

## Conventions

- **No external runtime dependencies.** The app uses only Python stdlib (`urllib.request`, `json`, `sys`). Do not add packages to `[project.dependencies]`.
- Follow the ruff lint rules configured in `pyproject.toml`.
- Use type hints and docstrings (Google convention) on all public functions.
- Target Python 3.13+.
