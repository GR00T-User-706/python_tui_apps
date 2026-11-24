# Changelog

## Unreleased

- Replaced the obsolete hard-coded launcher installer with a single Termux package build/install flow.
- Added one package manifest covering all 14 suite components.
- Added distinct package commands for every component, including the non-TUI `chunker`.
- Made the repository root `/VERSION` the version source used when building the package.
