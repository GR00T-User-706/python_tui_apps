# Termux TUI Suite

This directory defines the single Termux package for the repository's application suite.

The package installs these distinct commands:

- `fieldlog`
- `binary-scope`
- `cdet`
- `chunker`
- `disk-scope`
- `expense-tracker`
- `filesystem-explorer`
- `log-forge`
- `net-scope`
- `system-observatory`
- `task-forge`
- `termux-api-explorer`
- `time-punch`
- `work-pay-tracker`

`chunker` is intentionally included even though it is not a TUI.

## Versioning

The repository root `/VERSION` is the sole authoritative suite version.

`install_launchers.sh` reads that file and passes the value to `termux-create-package --pkg-version`. No suite-local `VERSION` file is used.

The individual applications remain source components of this repository. They are not emitted as separate Termux packages by this suite packaging layer.

## Build and install

From the repository:

```bash
./termux_tui_suite/install_launchers.sh
```

The script:

1. Reads and validates the root `VERSION`.
2. Builds one `termux-tui-suite_<VERSION>_all.deb` package with the repository's `termux-create-package`.
3. Installs that package with `apt`.

The resulting package is written to `termux_tui_suite/dist/`.

## Runtime dependencies

The package declares the Termux `python` package dependency.

The applications retain their own Python-level dependency requirements. In particular, the Textual applications require the Textual dependency declared by their project metadata. This packaging layer does not rewrite or vendor those Python dependencies.

## Packaging layout

Application source trees are installed under:

```
$PREFIX/share/termux-tui-suite/
```

Each command is installed under:

```
$PREFIX/bin/
```

The command launchers set `PYTHONPATH` to the corresponding packaged application tree and invoke the application's existing entry point without modifying application source code.
