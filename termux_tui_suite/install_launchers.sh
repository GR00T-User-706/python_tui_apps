#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd -- "$SCRIPT_DIR/.." && pwd)"
VERSION_FILE="$REPO_ROOT/VERSION"
MANIFEST="$SCRIPT_DIR/termux-package.yaml"
PACKAGE_BUILDER="$REPO_ROOT/termux-create-package"
DEB_DIR="$SCRIPT_DIR/dist"

if [[ ! -f "$VERSION_FILE" ]]; then
    printf 'error: VERSION file not found: %s\n' "$VERSION_FILE" >&2
    exit 1
fi

if [[ ! -x "$PACKAGE_BUILDER" ]]; then
    printf 'error: termux-create-package not found or not executable: %s\n' "$PACKAGE_BUILDER" >&2
    exit 1
fi

VERSION="$(tr -d '[:space:]' < "$VERSION_FILE")"

if [[ ! "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+([.-][0-9A-Za-z.-]+)?$ ]]; then
    printf 'error: invalid repository version: %s\n' "$VERSION" >&2
    exit 1
fi

mkdir -p "$DEB_DIR"

printf 'Building termux-tui-suite version %s\n' "$VERSION"

cd "$SCRIPT_DIR"

python "$PACKAGE_BUILDER" \
    --pkg-version "$VERSION" \
    --deb-dir "$DEB_DIR" \
    "$MANIFEST"

PACKAGE="$DEB_DIR/termux-tui-suite_${VERSION}_all.deb"

if [[ ! -f "$PACKAGE" ]]; then
    printf 'error: expected package was not created: %s\n' "$PACKAGE" >&2
    exit 1
fi

printf 'Installing %s\n' "$PACKAGE"
apt install -y "$PACKAGE"

printf 'Installed termux-tui-suite %s\n' "$VERSION"
