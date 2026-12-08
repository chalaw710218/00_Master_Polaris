$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$WorkspaceRoot = (Resolve-Path (Join-Path $ScriptDir "..\..")).Path
$GuardPy = (Resolve-Path (Join-Path $ScriptDir "run_no_cloth_threads_scheduler.py")).Path
$PythonwExe = "C:\Python312\pythonw.exe"
if (-not (Test-Path $PythonwExe)) {
    throw "pythonw.exe not found at $PythonwExe"
}

$TaskName = "LifeButler_NoCloth_Scheduler_Guard"

$Action = New-ScheduledTaskAction `
    -Execute $PythonwExe `
    -Argument ('"{0}"' -f $GuardPy) `
    -WorkingDirectory $WorkspaceRoot

$TriggerRepeat = New-ScheduledTaskTrigger `
    -Once `
    -At (Get-Date).AddMinutes(1) `
    -RepetitionInterval (New-TimeSpan -Minutes 5) `
    -RepetitionDuration (New-TimeSpan -Days 7)

$Settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -ExecutionTimeLimit ([TimeSpan]::Zero) `
    -MultipleInstances IgnoreNew

$LogonTriggerIncluded = $false
try {
    $TriggerLogon = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
    Register-ScheduledTask `
        -TaskName $TaskName `
        -Action $Action `
        -Trigger @($TriggerLogon, $TriggerRepeat) `
        -Settings $Settings `
        -Description "LifeButler No-Cloth-Island Dual-Platform Scheduler Guard (Boot + 5m Watchdog)" `
        -Force | Out-Null
    $LogonTriggerIncluded = $true
} catch {
    Register-ScheduledTask `
        -TaskName $TaskName `
        -Action $Action `
        -Trigger @($TriggerRepeat) `
        -Settings $Settings `
        -Description "LifeButler No-Cloth-Island Dual-Platform Scheduler Guard (5m Watchdog)" `
        -Force | Out-Null
}

function ConvertTo-VbsUnicodeExpr([string]$s) {
    $parts = New-Object System.Collections.Generic.List[string]
    $buf = ""
    foreach ($ch in $s.ToCharArray()) {
        $code = [int]$ch
        if ($code -ge 32 -and $code -le 126 -and $ch -ne '"') {
            $buf += $ch
        } else {
            if ($buf.Length -gt 0) {
                $parts.Add('"' + $buf + '"')
                $buf = ""
            }
            $parts.Add("ChrW($code)")
        }
    }
    if ($buf.Length -gt 0) {
        $parts.Add('"' + $buf + '"')
    }
    return ($parts -join " & ")
}

$StartupDir = [Environment]::GetFolderPath("Startup")
$StartupVbs = Join-Path $StartupDir "LifeButler_NoCloth_Scheduler_Guard.vbs"

$VbsGuardExpr = ConvertTo-VbsUnicodeExpr $GuardPy
$VbsRootExpr = ConvertTo-VbsUnicodeExpr $WorkspaceRoot
$VbsPywExpr = ConvertTo-VbsUnicodeExpr $PythonwExe

$VbsContent = @"
Option Explicit
Dim fso, sh, guardPy, wsRoot, pywExe, waited
Set fso = CreateObject("Scripting.FileSystemObject")
Set sh = CreateObject("WScript.Shell")

guardPy = $VbsGuardExpr
wsRoot = $VbsRootExpr
pywExe = $VbsPywExpr

' Wait up to 90s on boot/login for Google Drive virtual folder to mount
waited = 0
Do While (Not fso.FileExists(guardPy)) And (waited < 90)
    WScript.Sleep 3000
    waited = waited + 3
Loop

If fso.FileExists(guardPy) And fso.FileExists(pywExe) Then
    sh.CurrentDirectory = wsRoot
    sh.Run Chr(34) & pywExe & Chr(34) & " " & Chr(34) & guardPy & Chr(34), 0, False
End If
"@

Set-Content -Path $StartupVbs -Value $VbsContent -Encoding Ascii

Write-Output "TASK_REGISTERED=$TaskName"
Write-Output "LOGON_TRIGGER_IN_SCHTASKS=$LogonTriggerIncluded"
Write-Output "STARTUP_VBS=$StartupVbs"
Write-Output "STARTUP_VBS_EXISTS=$(Test-Path $StartupVbs)"
