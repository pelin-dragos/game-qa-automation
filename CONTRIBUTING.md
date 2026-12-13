# Contributing

```
uv sync
uv run pre-commit install
uv run ruff check . && uv run ruff format --check . && uv run mypy
uv run pytest
uv run python scripts/prove_defects.py   # needs the source files committed
```

- Work on a branch; `main` takes pull requests with green checks.
- Commit messages follow Conventional Commits.
- A new rule needs a test and a planted defect that the test catches.
- A level or rule changed on purpose: `uv run python scripts/record_replays.py`.
- A change of looks: `docker compose run --rm --build approve`, look, then `--write`.
- Everything in the game is our own: no art, sounds, fonts or names from other games.
- The Python image is pinned by digest and updated by hand.
