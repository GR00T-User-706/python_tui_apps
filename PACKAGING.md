# Packaging Roadmap

## Current state

Each TUI is independently packageable through its own `pyproject.toml`. Termux launchers are installed by `termux_tui_suite/install_launchers.sh`.

## Planned repository package

The repository-level package should be an orchestrator/distribution layer. It should not flatten application boundaries or force all applications into one Python runtime.

The eventual repository package should be able to:

1. Discover maintained TUI projects.
2. Read each application's package metadata.
3. Resolve each application's dependencies.
4. Build individual artifacts.
5. Install or stage individual launchers.
6. Build the aggregate repository distribution.
7. Preserve application-specific data and upgrade boundaries.

Actual package builds and installed-package tests are not claimed by this commit.
