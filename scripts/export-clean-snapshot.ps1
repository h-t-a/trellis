<#
.SYNOPSIS
    Exports a clean, zero-history v1.0.0 public OSS snapshot of Trellis and runs double-blind verification ([REQ-TRL-62]).

.DESCRIPTION
    Copies only git-tracked files from HEAD (zero .git history) into a fresh target directory,
    initializes a single-commit git repository using a GitHub noreply email, and executes the full
    Trellis verification battery (workspace doctor, secret/PAN scan, full unittest suite including
    REQ-TRL-25 OSS scrub, and standalone .pyz functional smoke test) inside the exported snapshot.

    Tier 3 Safety Rule: This script NEVER pushes to any remote repository or changes GitHub visibility.
    A human release owner must review the verified snapshot and run git push manually.

.EXAMPLE
    .\scripts\export-clean-snapshot.ps1 -Destination ..\trellis-v1-clean -AuthorName "Htay Than Aung" -AuthorEmail "123456+username@users.noreply.github.com"
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$Destination,

    [Parameter(Mandatory = $true)]
    [string]$AuthorName,

    [Parameter(Mandatory = $true)]
    [string]$AuthorEmail,

    [string]$Branch = "main",

    [string]$VersionTag = "v1.0.0"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

if ($AuthorEmail -notmatch '@users\.noreply\.github\.com$') {
    throw "AuthorEmail must end with '@users.noreply.github.com' to prevent personal email leakage in public git history (got '$AuthorEmail')."
}

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$DestPath = [System.IO.Path]::GetFullPath($Destination)

if (Test-Path $DestPath) {
    $existing = @(Get-ChildItem -Force $DestPath)
    if ($existing.Count -gt 0) {
        throw "Destination '$DestPath' already exists and is not empty. Choose a fresh directory."
    }
} else {
    New-Item -ItemType Directory -Path $DestPath -Force | Out-Null
}

Write-Host "[1/5] Exporting tracked HEAD snapshot (zero .git history) to $DestPath ..." -ForegroundColor Cyan
$ArchiveTar = Join-Path ([System.IO.Path]::GetTempPath()) ("trellis-snapshot-" + [guid]::NewGuid().ToString("N") + ".tar")
try {
    Push-Location $RepoRoot
    & git archive --format=tar --output="$ArchiveTar" HEAD
    if ($LASTEXITCODE -ne 0) { throw "git archive failed with exit code $LASTEXITCODE" }
    Pop-Location

    & tar -xf "$ArchiveTar" -C "$DestPath"
    if ($LASTEXITCODE -ne 0) { throw "tar extraction failed with exit code $LASTEXITCODE" }
} finally {
    if (Test-Path $ArchiveTar) { Remove-Item $ArchiveTar -Force }
}

if (Test-Path (Join-Path $DestPath ".git")) {
    throw "Unexpected .git directory found inside exported snapshot!"
}

Write-Host "[2/5] Initializing fresh single-commit git repository ($Branch) with noreply author ..." -ForegroundColor Cyan
Push-Location $DestPath
try {
    & git init -b $Branch | Out-Null
    & git config user.name $AuthorName
    & git config user.email $AuthorEmail
    & git add -A
    & git commit -m "chore(release): initial public snapshot $VersionTag" | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "git commit failed" }

    Write-Host "[3/5] Running Trellis workspace doctor (--check) ..." -ForegroundColor Cyan
    $docOut = & python -m trellis_mcp --check
    if ($LASTEXITCODE -ne 0 -or ($docOut -join "`n") -notmatch '\*\*HEALTHY\*\*') {
        throw "Workspace doctor failed on exported snapshot:`n$($docOut -join "`n")"
    }

    Write-Host "[4/5] Running Trellis secret/PAN scanner (tool_trellis_scan) ..." -ForegroundColor Cyan
    & python -c "import sys; from trellis_mcp.tools import tool_trellis_scan; res = tool_trellis_scan({'scan_deps': False}); txt = res['content'][0]['text']; print(txt); sys.exit(1 if '**FAIL**' in txt else 0)"
    if ($LASTEXITCODE -ne 0) { throw "tool_trellis_scan failed on exported snapshot" }

    Write-Host "[5/5] Running full unittest suite (including REQ-TRL-25 scrub) and .pyz smoke test ..." -ForegroundColor Cyan
    & python -m unittest discover -s tests -v
    if ($LASTEXITCODE -ne 0) { throw "unittest suite failed on exported snapshot" }

    $PyzOut = Join-Path ([System.IO.Path]::GetTempPath()) ("trellis-smoke-" + [guid]::NewGuid().ToString("N") + ".pyz")
    try {
        & python -m trellis_mcp --build-pyz "$PyzOut"
        if ($LASTEXITCODE -ne 0) { throw "--build-pyz failed" }
        & python "$PyzOut" --version
        if ($LASTEXITCODE -ne 0) { throw ".pyz --version failed" }
    } finally {
        if (Test-Path $PyzOut) { Remove-Item $PyzOut -Force }
    }
} finally {
    Pop-Location
}

Write-Host ""
Write-Host "Clean Snapshot $VersionTag VERIFIED at: $DestPath" -ForegroundColor Green
Write-Host "Human Release Owner Next Steps (Tier 3 — manual execution only):" -ForegroundColor Yellow
Write-Host "  1. Inspect git log & status in '$DestPath': git log --stat --format=fuller"
Write-Host "  2. Create a fresh GitHub repository (staging Private first recommended), then:"
Write-Host "       cd '$DestPath'"
Write-Host "       git remote add origin https://github.com/<owner>/<public-repo>.git"
Write-Host "       git push -u origin $Branch"
Write-Host "       git tag -a $VersionTag -m 'Release $VersionTag'"
Write-Host "       git push origin $VersionTag"
