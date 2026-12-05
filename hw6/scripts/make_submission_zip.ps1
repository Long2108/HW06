param(
    [string]$StudentId = "23120058",
    [string]$Grade = "092"
)

$ErrorActionPreference = "Stop"
$hw6Dir = Resolve-Path (Join-Path $PSScriptRoot "..")
$outZip = Join-Path (Split-Path $hw6Dir -Parent) "${StudentId}_HW06_AI_API_${Grade}.zip"

if (Test-Path $outZip) { Remove-Item $outZip -Force }

$stage = Join-Path $env:TEMP "hw06_stage_$StudentId"
if (Test-Path $stage) { Remove-Item $stage -Recurse -Force }
New-Item -ItemType Directory -Path $stage | Out-Null

Copy-Item (Join-Path $hw6Dir "README.md") $stage
Copy-Item (Join-Path $hw6Dir "test-cases") (Join-Path $stage "test-cases") -Recurse
Copy-Item (Join-Path $hw6Dir "postman") (Join-Path $stage "postman") -Recurse
Copy-Item (Join-Path $hw6Dir "data") (Join-Path $stage "data") -Recurse
Copy-Item (Join-Path $hw6Dir "openapi") (Join-Path $stage "openapi") -Recurse
Copy-Item (Join-Path $hw6Dir "reports") (Join-Path $stage "reports") -Recurse
Copy-Item (Join-Path $hw6Dir "pdf") (Join-Path $stage "pdf") -Recurse
Copy-Item (Join-Path $hw6Dir "agent-skill") (Join-Path $stage "agent-skill") -Recurse

$repoRoot = Split-Path $hw6Dir -Parent
$wfSrc = Join-Path $repoRoot ".github"
if (Test-Path $wfSrc) {
    Copy-Item $wfSrc (Join-Path $stage ".github") -Recurse
}

Compress-Archive -Path (Join-Path $stage "*") -DestinationPath $outZip -Force
Remove-Item $stage -Recurse -Force
Write-Host "Created submission package: $outZip"
