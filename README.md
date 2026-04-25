# qrush

Qvantel runtime CLI — distributes skills, agents, and MCP servers to Claude Code and GitHub Copilot.

> **Status:** Sprint 1 in progress. See `design-assets-cli/` for the visual design (variation 02g, VΛ Mark).

## Local development

```bash
uv sync
uv run qrush --version           # qrush 0.1.0
uv run pytest -q
uv run ruff check .
uv run pyright
```

## Install pre-commit hooks

```bash
uv run pre-commit install
```

A full README with install + first-run instructions ships with v0.1.0 (Task 15).
