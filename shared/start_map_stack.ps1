# Start catalog (9876) + viewer (5500) together.
#   cd C:\Users\nordl\nordl-discovery-lab
#   powershell -File .\shared\start_map_stack.ps1
#   powershell -File .\shared\start_map_stack.ps1 --publish

$ErrorActionPreference = "Stop"
$Shared = $PSScriptRoot
$Repo = Split-Path $Shared -Parent
Set-Location $Repo
Write-Host "Repo: $Repo"
python (Join-Path $Shared "start_map_stack.py") @args
