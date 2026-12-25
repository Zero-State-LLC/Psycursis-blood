<#
.SYNOPSIS
  Deterministic, headless-safe Windows UI Automation smoke test for Psycursis-blood.

.DESCRIPTION
  Runs cleanly on windows-latest GitHub Actions runners without requiring an
  interactive desktop session:
    1. Verifies psycursis.exe --version, --doctor, and --check-capabilities exit 0
       and emit valid JSON (reporting desktop_windows / Windows host capability status).
    2. Verifies Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes loads cleanly.
    3. Exercises [System.Windows.Automation.AutomationElement]::RootElement read without throwing.
    4. Round-trips the exact <temp>\desktop\windows_bounds.json schema used by
       pkg/psy_backends/windows_desktop_uia.blood and cleans up the temp directory.
    5. Sends MCP stdio JSON-RPC calls exercising cursor_batch desktop_windows
       (read mode + destructive safety guard) and asserts non-crashing structured JSON.
#>
param(
    [string]$Bin = ".\psycursis.exe"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Assert-True {
    param(
        [bool]$Condition,
        [string]$Message
    )
    if (-not $Condition) {
        throw "ASSERTION FAILED: $Message"
    }
}

$resolvedBin = (Resolve-Path -Path $Bin).Path
Write-Host "Using binary: $resolvedBin"
Write-Host "PowerShell edition: $($PSVersionTable.PSEdition) $($PSVersionTable.PSVersion)"

# ---------------------------------------------------------------------------
# 1. Verify --version, --doctor, and --check-capabilities
# ---------------------------------------------------------------------------
$versionOut = (& $resolvedBin --version | Out-String).Trim()
Assert-True ($LASTEXITCODE -eq 0) "--version exited with code $LASTEXITCODE"
Assert-True ($versionOut -match '^psycursis\s+\d+\.\d+\.\d+') "unexpected --version output: $versionOut"
Write-Host "ok: --version => $versionOut"

$doctorRaw = (& $resolvedBin --doctor | Out-String).Trim()
Assert-True ($LASTEXITCODE -eq 0) "--doctor exited with code $LASTEXITCODE"
$doctor = $doctorRaw | ConvertFrom-Json
Assert-True ($doctor.PSObject.Properties.Name -contains 'self_test' -and $null -ne $doctor.self_test) "--doctor missing self_test field"
Assert-True ([bool]$doctor.self_test.ok) "--doctor self_test.ok is not true: $doctorRaw"
Assert-True ($doctor.PSObject.Properties.Name -contains 'profile_counts' -and $doctor.profile_counts.full -eq 75) "--doctor profile_counts.full expected 75"
Assert-True ($doctor.PSObject.Properties.Name -contains 'capabilities' -and $null -ne $doctor.capabilities) "--doctor missing capabilities object"
Write-Host "ok: --doctor => version=$($doctor.version) full=$($doctor.profile_counts.full) self_test.ok=$($doctor.self_test.ok)"

$capsRaw = (& $resolvedBin --backend mock --check-capabilities | Out-String).Trim()
Assert-True ($LASTEXITCODE -eq 0) "--check-capabilities exited with code $LASTEXITCODE"
$caps = $capsRaw | ConvertFrom-Json
foreach ($field in @('os', 'display_server', 'max_cursors', 'available_tiers', 'parallel_drag_mode', 'notes')) {
    Assert-True ($caps.PSObject.Properties.Name -contains $field) "--check-capabilities missing field '$field': $capsRaw"
}
$hasDesktopWindowsCap = ($caps.PSObject.Properties.Name -contains 'desktop_windows') -or
    ($caps.available_tiers -contains 'windows_desktop_uia') -or
    (($caps.notes -join ' ') -match 'Win32|desktop_windows|UIAutomation')
if ($hasDesktopWindowsCap) {
    Write-Host "ok: --check-capabilities includes desktop_windows / Win32 capability info"
} else {
    Write-Host "note: --check-capabilities valid JSON (os=$($caps.os), display_server=$($caps.display_server), parallel_drag_mode=$($caps.parallel_drag_mode)); desktop_windows/win32 field is not yet emitted by detect_host_capabilities"
}

# ---------------------------------------------------------------------------
# 2. Verify UIAutomationClient and UIAutomationTypes load cleanly
# ---------------------------------------------------------------------------
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
Assert-True ($null -ne ('System.Windows.Automation.AutomationElement' -as [type])) "AutomationElement type not available after Add-Type"
Assert-True ($null -ne ('System.Windows.Automation.ControlType' -as [type])) "ControlType type not available after Add-Type"
Write-Host "ok: Add-Type UIAutomationClient,UIAutomationTypes loaded"

# ---------------------------------------------------------------------------
# 3. Exercise AutomationElement.RootElement read without throwing
# ---------------------------------------------------------------------------
$root = [System.Windows.Automation.AutomationElement]::RootElement
Assert-True ($null -ne $root) "AutomationElement.RootElement returned null"
$rootName = $root.Current.Name
Write-Host "ok: AutomationElement.RootElement readable (name='$rootName')"

# ---------------------------------------------------------------------------
# 4. Round-trip <temp>\desktop\windows_bounds.json persistence schema
#    Matches pkg/psy_backends/windows_desktop_uia.blood (desktop_bounds_path,
#    build_arrange_script, build_restore_script).
# ---------------------------------------------------------------------------
$tempRoot = Join-Path ([System.IO.Path]::GetTempPath()) ("psycursis-win-uia-smoke-" + [Guid]::NewGuid().ToString("N"))
try {
    $boundsPath = Join-Path (Join-Path $tempRoot "desktop") "windows_bounds.json"
    $boundsDir = Split-Path -Parent $boundsPath
    if ($boundsDir -and -not (Test-Path $boundsDir)) {
        New-Item -ItemType Directory -Force -Path $boundsDir | Out-Null
    }
    Assert-True (Test-Path $boundsDir) "failed to create bounds parent directory $boundsDir"

    $savedBounds = @(
        @{
            window = 'PsySmokeWindow'
            hwnd   = 123456
            x      = 100
            y      = 120
            width  = 800
            height = 600
        }
    )
    $savedBounds | ConvertTo-Json -Compress -Depth 6 | Set-Content -Path $boundsPath -Encoding UTF8
    Assert-True (Test-Path $boundsPath) "bounds file was not written at $boundsPath"

    $savedMap = @{}
    $rawBounds = Get-Content -Path $boundsPath -Raw -Encoding UTF8 | ConvertFrom-Json
    foreach ($b in @($rawBounds)) {
        if ($null -ne $b -and $b.window) {
            $savedMap[[string]$b.window] = $b
        }
    }
    Assert-True ($savedMap.ContainsKey('PsySmokeWindow')) "round-tripped windows_bounds.json missing 'PsySmokeWindow'"
    $entry = $savedMap['PsySmokeWindow']
    Assert-True ([int64]$entry.hwnd -eq 123456) "hwnd mismatch: $($entry.hwnd)"
    Assert-True ([int]$entry.x -eq 100) "x mismatch: $($entry.x)"
    Assert-True ([int]$entry.y -eq 120) "y mismatch: $($entry.y)"
    Assert-True ([int]$entry.width -eq 800) "width mismatch: $($entry.width)"
    Assert-True ([int]$entry.height -eq 600) "height mismatch: $($entry.height)"
    Write-Host "ok: windows_bounds.json round-trip schema verified"
} finally {
    if (Test-Path $tempRoot) {
        Remove-Item -Recurse -Force $tempRoot -ErrorAction SilentlyContinue
    }
}

# ---------------------------------------------------------------------------
# 5. Exercise psycursis.exe desktop_windows inspect/read and destructive guard
#    via MCP stdio JSON-RPC (must never crash and must emit structured JSON).
# ---------------------------------------------------------------------------
$rpcRequests = @(
    @{
        jsonrpc = '2.0'
        id      = 1
        method  = 'initialize'
        params  = @{
            protocolVersion = '2025-11-25'
            capabilities    = @{}
            clientInfo      = @{ name = 'win-uia-smoke'; version = '1.0' }
        }
    },
    @{
        jsonrpc = '2.0'
        id      = 2
        method  = 'tools/call'
        params  = @{
            name      = 'cursor_batch'
            arguments = @{
                actions = @(
                    @{
                        action   = 'desktop_windows'
                        mode     = 'read'
                        windows  = @('PsycursisSmokeNoSuchWindow')
                        controls = @('Display')
                    }
                )
            }
        }
    },
    @{
        jsonrpc = '2.0'
        id      = 3
        method  = 'tools/call'
        params  = @{
            name      = 'cursor_batch'
            arguments = @{
                actions = @(
                    @{
                        action = 'desktop_windows'
                        mode   = 'run'
                        lanes  = @(
                            @{
                                window = 'Admin'
                                steps  = @(
                                    @{ press = 'Delete Account' }
                                )
                            }
                        )
                    }
                )
            }
        }
    }
)

$stdinLines = @($rpcRequests | ForEach-Object { $_ | ConvertTo-Json -Compress -Depth 12 })
$stdinPayload = ($stdinLines -join "`n") + "`n"
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
$psi = New-Object System.Diagnostics.ProcessStartInfo
$psi.FileName = $resolvedBin
$psi.Arguments = '--backend mock --tool-profile full'
$psi.UseShellExecute = $false
$psi.RedirectStandardInput = $true
$psi.RedirectStandardOutput = $true
$psi.RedirectStandardError = $true
$psi.StandardOutputEncoding = $utf8NoBom
$psi.StandardErrorEncoding = $utf8NoBom
$proc = [System.Diagnostics.Process]::Start($psi)
$inBytes = $utf8NoBom.GetBytes($stdinPayload)
$proc.StandardInput.BaseStream.Write($inBytes, 0, $inBytes.Length)
$proc.StandardInput.BaseStream.Flush()
$proc.StandardInput.BaseStream.Close()
$stdoutTask = $proc.StandardOutput.ReadToEndAsync()
$stderrTask = $proc.StandardError.ReadToEndAsync()
$proc.WaitForExit()
$stdoutText = $stdoutTask.Result
$stderrText = $stderrTask.Result
$exitCode = $proc.ExitCode
if ($exitCode -ne 0) {
    Write-Host "stderr: $stderrText"
}
Assert-True ($exitCode -eq 0) "MCP stdio desktop_windows smoke exited with code $exitCode"

$byId = @{}
foreach ($line in @($stdoutText -split "`r?`n")) {
    $trimmed = ([string]$line).Trim()
    if ([string]::IsNullOrEmpty($trimmed)) { continue }
    $obj = $trimmed | ConvertFrom-Json
    Assert-True ($obj.jsonrpc -eq '2.0') "invalid jsonrpc frame: $trimmed"
    if (($obj.PSObject.Properties.Name -contains 'id') -and ($null -ne $obj.id)) {
        $byId[[int]$obj.id] = $obj
    }
}

if (-not $byId.ContainsKey(1)) {
    Write-Host "raw stdout: $stdoutText"
    Write-Host "raw stderr: $stderrText"
}
Assert-True ($byId.ContainsKey(1)) "missing MCP initialize response (id=1)"
Assert-True ($byId[1].result.protocolVersion -eq '2025-11-25') "unexpected protocolVersion: $($byId[1].result.protocolVersion)"

Assert-True ($byId.ContainsKey(2)) "missing desktop_windows read response (id=2)"
$readText = [string]$byId[2].result.content[0].text
$readBatch = $readText | ConvertFrom-Json
Assert-True ($readBatch.count -eq 1) "expected 1 batch result for desktop_windows read, got $($readBatch.count)"
$readRes = $readBatch.results[0]
Assert-True ($readRes.backend -eq 'windows_desktop_uia') "unexpected backend for read: $($readRes.backend)"
Assert-True ($readRes.mode -eq 'read') "unexpected mode for read: $($readRes.mode)"
Write-Host "ok: desktop_windows read returned structured JSON (ok=$($readRes.ok), backend=$($readRes.backend), mode=$($readRes.mode))"

Assert-True ($byId.ContainsKey(3)) "missing desktop_windows destructive guard response (id=3)"
$guardText = [string]$byId[3].result.content[0].text
$guardBatch = $guardText | ConvertFrom-Json
$guardRes = $guardBatch.results[0]
Assert-True (-not [bool]$guardRes.ok) "expected destructive press step to be blocked"
Assert-True ($guardRes.error -eq 'safety_guard_blocked') "expected safety_guard_blocked, got $($guardRes.error)"
Assert-True ($guardRes.reason_code -eq 'destructive_blocked') "expected destructive_blocked, got $($guardRes.reason_code)"
Write-Host "ok: desktop_windows destructive guard blocked unsafe step (reason_code=$($guardRes.reason_code))"

Write-Host "PASS: Windows UIA headless-safe smoke suite completed"
