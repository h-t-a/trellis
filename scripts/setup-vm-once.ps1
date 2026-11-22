<#
.SYNOPSIS
    Hardened one-time Windows host setup for Trellis MCP (trellis-mcp) ([REQ-TRL-24, REQ-TRL-52]).

.DESCRIPTION
    1. Copies trellis-mcp.pyz into $InstallDir (explicit -PyzSourcePath or local .\dist\trellis-mcp.pyz).
    2. Verifies system-wide Python (accessible to $ServiceAccount) and confirms TCP $Port is free.
    3. Configures an idempotent, scoped Windows Firewall inbound rule restricted to -AllowedRemoteAddress.
    4. Idempotently initializes hashed API keys and grants least-privilege NTFS ACLs to $ServiceAccount.
    5. Registers a least-privilege Windows Scheduled Task with --bundle-signing-key and --allowed-host, then probes /healthz.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $false)]
    [string]$InstallDir = "C:\Trellis",

    [Parameter(Mandatory = $false)]
    [string]$BindHost = "127.0.0.1",

    [Parameter(Mandatory = $false)]
    [int]$Port = 8443,

    [Parameter(Mandatory = $false)]
    [string]$PyzSourcePath = "",

    [Parameter(Mandatory = $false)]
    [string]$TlsCert = "",

    [Parameter(Mandatory = $false)]
    [string]$TlsKey = "",

    [Parameter(Mandatory = $false)]
    [string]$PublicUrl = "",

    [Parameter(Mandatory = $false)]
    [string]$BundleSigningKey = "",

    [Parameter(Mandatory = $false)]
    [string[]]$AllowedHost = @(),

    [Parameter(Mandatory = $false)]
    [string]$AllowedRemoteAddress = "127.0.0.1",

    [Parameter(Mandatory = $false)]
    [string]$ServiceAccount = "NT AUTHORITY\LocalService",

    [Parameter(Mandatory = $false)]
    [string]$InitialTeamLabel = "team-alpha"
)

$ErrorActionPreference = "Stop"

if ([string]::IsNullOrWhiteSpace($PyzSourcePath)) {
    $Candidates = @(
        (Join-Path $PSScriptRoot "..\dist\trellis-mcp.pyz"),
        ".\trellis-mcp.pyz"
    )
    foreach ($c in $Candidates) {
        if (Test-Path $c) {
            $PyzSourcePath = (Resolve-Path $c).Path
            break
        }
    }
}

$IsLoopback = $BindHost -in @("127.0.0.1", "localhost", "::1")
if (-not $IsLoopback -and ([string]::IsNullOrWhiteSpace($TlsCert) -or [string]::IsNullOrWhiteSpace($TlsKey))) {
    throw "Non-loopback bind ($BindHost) requires -TlsCert and -TlsKey (or keep -BindHost 127.0.0.1 behind a TLS reverse proxy)."
}

# Verify system-wide Python installation accessible by $ServiceAccount ([REQ-TRL-52])
$PythonExe = (Get-Command python -ErrorAction Stop).Source
if (($PythonExe -like "$env:USERPROFILE*") -or ($PythonExe -match "\\Users\\[^\\]+\\AppData\\")) {
    throw "Detected per-user Python at '$PythonExe'. '$ServiceAccount' cannot execute per-user binaries under $env:USERPROFILE; install Python system-wide (e.g. C:\Program Files\Python313\python.exe)."
}

Write-Host "==> [1/5] Preparing $InstallDir..." -ForegroundColor Cyan
New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null
$TargetPyz = Join-Path $InstallDir "trellis-mcp.pyz"
$KeysFile = Join-Path $InstallDir ".trellis_keys.json"
$AuditLog = Join-Path $InstallDir ".trellis-audit.jsonl"

Stop-ScheduledTask -TaskName "TrellisMCP" -ErrorAction SilentlyContinue
if ((-not [string]::IsNullOrWhiteSpace($PyzSourcePath)) -and (Test-Path $PyzSourcePath)) {
    Copy-Item -Path $PyzSourcePath -Destination $TargetPyz -Force
    Write-Host "    Copied $PyzSourcePath -> $TargetPyz" -ForegroundColor Green
}
if (-not (Test-Path $TargetPyz)) {
    throw "trellis-mcp.pyz not found. Build it with 'python -m trellis_mcp --build-pyz dist/trellis-mcp.pyz' or pass -PyzSourcePath."
}

$ExistingConn = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
if ($null -ne $ExistingConn) {
    $Proc = Get-Process -Id $ExistingConn.OwningProcess -ErrorAction SilentlyContinue
    $ProcDesc = if ($null -ne $Proc) { "$($Proc.ProcessName) (PID $($Proc.Id))" } else { "PID $($ExistingConn.OwningProcess)" }
    throw "Port $Port is already in use by $ProcDesc. Choose another -Port or stop that service manually before retrying."
}

Write-Host "==> [2/5] Configuring Idempotent Scoped Firewall Rule (TCP $Port, RemoteAddress=$AllowedRemoteAddress)..." -ForegroundColor Cyan
$RuleName = "Trellis MCP Server (TCP $Port)"
if (Get-NetFirewallRule -DisplayName $RuleName -ErrorAction SilentlyContinue) {
    Set-NetFirewallRule -DisplayName $RuleName -Direction Inbound -Protocol TCP -LocalPort $Port -RemoteAddress $AllowedRemoteAddress -Action Allow | Out-Null
} else {
    New-NetFirewallRule -DisplayName $RuleName -Direction Inbound -LocalPort $Port -Protocol TCP -RemoteAddress $AllowedRemoteAddress -Action Allow | Out-Null
}

Write-Host "==> [3/5] Idempotently Initializing Hashed Key Store & Service Account NTFS ACLs..." -ForegroundColor Cyan
$ExistingKeys = @()
if (Test-Path $KeysFile) {
    $KeysListObj = (& $PythonExe $TargetPyz --list-keys --keys-file $KeysFile | Out-String) | ConvertFrom-Json
    if ($null -ne $KeysListObj -and $null -ne $KeysListObj.keys) {
        $ExistingKeys = @($KeysListObj.keys | Where-Object { -not $_.revoked })
    }
}

$HasAdmin = ($ExistingKeys | Where-Object { $_.role -eq "admin" }).Count -gt 0
$HasTeam  = ($ExistingKeys | Where-Object { $_.label -eq $InitialTeamLabel }).Count -gt 0
$AdminKeyJson = "(existing active admin key retained in $KeysFile)"
$TeamKeyJson  = "(existing active member key '$InitialTeamLabel' retained in $KeysFile)"
if (-not $HasAdmin) {
    $AdminKeyJson = & $PythonExe $TargetPyz --generate-key admin --role admin --keys-file $KeysFile | Out-String
}
if (-not $HasTeam) {
    $TeamKeyJson  = & $PythonExe $TargetPyz --generate-key $InitialTeamLabel --role member --keys-file $KeysFile | Out-String
}

if ([string]::IsNullOrWhiteSpace($BundleSigningKey)) {
    $RandBytes = New-Object byte[] 32
    [System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($RandBytes)
    $BundleSigningKey = [System.BitConverter]::ToString($RandBytes).Replace("-", "").ToLowerInvariant()
}

# Grant $ServiceAccount explicit NTFS permissions so LocalService can read/write .trellis_keys.json & audit log ([REQ-TRL-52])
& icacls $InstallDir /grant "${ServiceAccount}:(OI)(CI)M" /Q | Out-Null
if (Test-Path $KeysFile) {
    & icacls $KeysFile /inheritance:r /grant:r "BUILTIN\Administrators:(F)" "${ServiceAccount}:(R,W)" /Q | Out-Null
}
if (-not [string]::IsNullOrWhiteSpace($TlsCert) -and (Test-Path $TlsCert)) {
    & icacls $TlsCert /grant "${ServiceAccount}:(R)" /Q | Out-Null
}
if (-not [string]::IsNullOrWhiteSpace($TlsKey) -and (Test-Path $TlsKey)) {
    & icacls $TlsKey /grant "${ServiceAccount}:(R)" /Q | Out-Null
}

# Assemble Host allowlist (stops DNS rebinding on non-loopback or 0.0.0.0 binds)
$ResolvedAllowedHosts = New-Object System.Collections.Generic.List[string]
foreach ($h in $AllowedHost) {
    if (-not [string]::IsNullOrWhiteSpace($h) -and -not $ResolvedAllowedHosts.Contains($h)) {
        $ResolvedAllowedHosts.Add($h.Trim())
    }
}
if (($BindHost -notin @("0.0.0.0", "::")) -and -not $ResolvedAllowedHosts.Contains($BindHost)) {
    $ResolvedAllowedHosts.Add($BindHost)
}
if (-not [string]::IsNullOrWhiteSpace($PublicUrl)) {
    try {
        $PubHost = ([System.Uri]$PublicUrl).Host
        if (-not [string]::IsNullOrWhiteSpace($PubHost) -and -not $ResolvedAllowedHosts.Contains($PubHost)) {
            $ResolvedAllowedHosts.Add($PubHost)
        }
    } catch { }
}

Write-Host "==> [4/5] Registering Least-Privilege Scheduled Task (Account: $ServiceAccount)..." -ForegroundColor Cyan
$ServerArgs = "`"$TargetPyz`" --serve-http --host $BindHost --port $Port --keys-file `"$KeysFile`" --audit-log `"$AuditLog`" --bundle-signing-key `"$BundleSigningKey`""
foreach ($ah in $ResolvedAllowedHosts) {
    $ServerArgs += " --allowed-host `"$ah`""
}
if (-not [string]::IsNullOrWhiteSpace($TlsCert) -and -not [string]::IsNullOrWhiteSpace($TlsKey)) {
    $ServerArgs += " --tls-cert `"$TlsCert`" --tls-key `"$TlsKey`""
}
if (-not [string]::IsNullOrWhiteSpace($PublicUrl)) {
    $ServerArgs += " --public-url `"$PublicUrl`""
}

$Action = New-ScheduledTaskAction -Execute $PythonExe -Argument $ServerArgs -WorkingDirectory $InstallDir
$Trigger = New-ScheduledTaskTrigger -AtStartup
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1)
$Principal = New-ScheduledTaskPrincipal -UserId $ServiceAccount -LogonType ServiceAccount -RunLevel Limited

Register-ScheduledTask -TaskName "TrellisMCP" -Action $Action -Trigger $Trigger `
    -Settings $Settings -Principal $Principal -Force | Out-Null
Start-ScheduledTask -TaskName "TrellisMCP"

Start-Sleep -Seconds 2
$Scheme = if (-not [string]::IsNullOrWhiteSpace($TlsCert)) { "https" } else { "http" }
$ProbeHost = if ($BindHost -in @("0.0.0.0", "::")) { "127.0.0.1" } else { $BindHost }
$HealthUrl = "${Scheme}://${ProbeHost}:${Port}/healthz"
Write-Host "==> [5/5] Verifying Health Probe ($HealthUrl)..." -ForegroundColor Cyan
$HealthParams = @{ Uri = $HealthUrl; TimeoutSec = 10 }
if ($Scheme -eq "https" -and $PSVersionTable.PSVersion.Major -ge 7) {
    $HealthParams["SkipCertificateCheck"] = $true
}
$Health = Invoke-RestMethod @HealthParams
Write-Host "    Health Status: $($Health | ConvertTo-Json -Compress)" -ForegroundColor Green

Write-Host "`n==================================================================" -ForegroundColor Green
Write-Host "  TRELLIS MCP SERVER DEPLOYED ($BindHost`:$Port)" -ForegroundColor Green
Write-Host "==================================================================" -ForegroundColor Green
Write-Host "1. Administrator Key (Store securely in a secret manager):" -ForegroundColor Yellow
Write-Host $AdminKeyJson
Write-Host "2. Initial Read-Only Member Key ($InitialTeamLabel):" -ForegroundColor Yellow
Write-Host $TeamKeyJson
Write-Host "3. Bundle Signing Key (Export as TRELLIS_BUNDLE_SIGNING_KEY on clients):" -ForegroundColor Yellow
Write-Host "   TRELLIS_BUNDLE_SIGNING_KEY=$BundleSigningKey"
