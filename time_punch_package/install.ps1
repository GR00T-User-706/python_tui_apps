$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

python -m venv .venv
& .venv\Scripts\python.exe -m pip install --upgrade pip
& .venv\Scripts\python.exe -m pip install .

Write-Host ""
Write-Host "Time Punch installed."
Write-Host "TUI: .venv\Scripts\time-punch-tui.exe"
Write-Host "CLI: .venv\Scripts\time-punch.exe --help"
