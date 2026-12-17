# Start catalog API (9876) + viewer static server (5500)
# Run from anywhere:
#   powershell -File C:\Users\nordl\nordl-discovery-lab\shared\start_map_stack.ps1

$ErrorActionPreference = "Stop"
$Repo = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
if (-not (Test-Path (Join-Path $PSScriptRoot "start_map_stack.py"))) {
  $Repo = Split-Path $PSScriptRoot -Parent
}
Set-Location (Split-Path $PSScriptRoot -Parent)
# $PSScriptRoot is shared/
Set-Location (Split-Path $PSScriptRoot -Parent)

Write-Host "Repo: $(Get-Location)"
python shared\start_map_stack.py @args
