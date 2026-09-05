# Termux package

This project includes a `termux-create-package` manifest.

Build from the project root:

```bash
termux-create-package termux-package.yaml
```

The generated package is:

```text
time-punch_0.1.0_all.deb
```

Install it with:

```bash
pkg install ./time-punch_0.1.0_all.deb
```

The package installs the Python application under:

```text
$PREFIX/share/time-punch
```

and the launcher under:

```text
$PREFIX/bin/time-punch
```

The launcher sets `PYTHONPATH` to the packaged application before invoking Python.

The SQLite database remains in the user's data directory and is not part of the package.

The package declares `python` as a Debian/Termux dependency. Textual is a Python dependency and must be present in the target environment:

```bash
python -c 'import textual; print(textual.__version__)'
```

The project currently targets Textual 8.x.
