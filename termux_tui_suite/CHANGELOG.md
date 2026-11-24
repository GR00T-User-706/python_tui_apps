# Changelog

## Unreleased

### Fixed
- Moved FieldLog's database, backups, and exports to portable per-user data storage.
- Preserve existing checkout data by copying it to the new data directory on first launch, creating its parent directory when needed; allow FIELDLOG_LEGACY_DATA_DIR to select another migration source.
- Package only FieldLog's application script so local databases and backups are not bundled into the suite package.

- Replaced the obsolete hard-coded launcher installer with a single Termux package build/install flow.
- Added one package manifest covering all 14 suite components.
- Added distinct package commands for every component, including the non-TUI `chunker`.
- Made the repository root `/VERSION` the version source used when building the package.
