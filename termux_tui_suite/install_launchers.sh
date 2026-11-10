#!/data/data/com.termux/files/usr/bin/bash
set -e
ROOT="/data/data/com.termux/files/home/storage/shared/Github/GR00T-User-706/python_tui_apps"
PREFIX_BIN="$PREFIX/bin"
mkdir -p "$PREFIX_BIN"
make_launcher(){ local name="$1" script="$2"; printf '%s\n' '#!/data/data/com.termux/files/usr/bin/bash' "exec python \"$ROOT/$script\" \"\$@\"" > "$PREFIX_BIN/$name"; chmod +x "$PREFIX_BIN/$name"; }
make_launcher filesystem-explorer filesystem_explorer/filesystem_explorer.py
make_launcher system-observatory system_observatory/system_observatory.py
make_launcher net-scope net_scope/net_scope.py
make_launcher log-forge log_forge/log_forge.py
make_launcher disk-scope disk_scope/disk_scope.py
make_launcher task-forge task_forge/task_forge.py
make_launcher binary-scope binary_scope/binary_scope.py
printf 'Installed TUI launchers in %s\n' "$PREFIX_BIN"
