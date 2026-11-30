# Windows wrapper for setup.py. Dry-run by default; pass -Apply to write.
# Usage: powershell -File setup\setup.ps1 [-Apply] [extra setup.py args]
param([switch]$Apply, [Parameter(ValueFromRemainingArguments = $true)] $Rest)

$py = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $py) { Write-Error "python not found on PATH"; exit 1 }

$argv = @("$PSScriptRoot\setup.py")
if ($Apply) { $argv += "--apply" }
if ($Rest) { $argv += $Rest }
& $py @argv
exit $LASTEXITCODE
