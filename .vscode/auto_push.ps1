param(
    [string]$ChangedFile = ""
)

$ErrorActionPreference = "Continue"
$repoDir = Split-Path -Parent $PSScriptRoot
$pendingFile = Join-Path $PSScriptRoot ".auto_push.pending"
$logFile = Join-Path $PSScriptRoot ".auto_push.log"

# Ignore files inside task_reminder/ or .git/
if ($ChangedFile -match '[\\/](task_reminder|\.git|__pycache__)[\\/]') {
    exit 0
}

function Write-Log {
    param([string]$Message)
    $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $line = "[$ts] $Message"
    Write-Output $line
    try {
        Add-Content -Path $logFile -Value $line -Encoding UTF8
        $lines = Get-Content -Path $logFile -ErrorAction SilentlyContinue
        if ($lines.Count -gt 200) {
            $lines | Select-Object -Last 200 | Set-Content -Path $logFile -Encoding UTF8
        }
    } catch {}
}

$mutexName = "Local\PythonPtitAutoPushMutex"
$mutex = New-Object System.Threading.Mutex($false, $mutexName)
$hasHandle = $false

try {
    try {
        $hasHandle = $mutex.WaitOne(0)
    } catch [System.Threading.AbandonedMutexException] {
        $hasHandle = $true
    }

    if (-not $hasHandle) {
        Set-Content -Path $pendingFile -Value (Get-Date -Format "o") -Encoding UTF8
        exit 0
    }

    Set-Location $repoDir

    $firstRun = $true
    while ($firstRun -or (Test-Path $pendingFile)) {
        $firstRun = $false
        if (Test-Path $pendingFile) {
            Remove-Item -Path $pendingFile -Force -ErrorAction SilentlyContinue
        }

        # Short debounce to batch rapid consecutive saves
        Start-Sleep -Seconds 2

        $status = git status --porcelain 2>&1
        if (-not $status) {
            $ahead = git rev-list --count "@{u}..HEAD" 2>$null
            if ($ahead -and [int]$ahead -gt 0) {
                Write-Log "Pushing $ahead unpushed commit(s)..."
                $pushOut = git push origin main 2>&1 | Out-String
                if ($LASTEXITCODE -eq 0) {
                    Write-Log "Pushed to GitHub successfully."
                } else {
                    Write-Log "Push failed: $($pushOut.Trim())"
                }
            } else {
                Write-Log "No changes to commit."
            }
            continue
        }

        $label = "workspace"
        if ($ChangedFile -and ($ChangedFile.StartsWith($repoDir, [System.StringComparison]::OrdinalIgnoreCase))) {
            $rel = $ChangedFile.Substring($repoDir.Length).TrimStart('\', '/')
            if ($rel) { $label = $rel -replace '\\', '/' }
        }
        $tsShort = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
        $commitMsg = "Auto-save: $label ($tsShort)"

        git add -A 2>&1 | Out-Null
        $commitOut = git commit -m $commitMsg 2>&1 | Out-String
        if ($LASTEXITCODE -ne 0) {
            Write-Log "Commit skipped: $($commitOut.Trim())"
            continue
        }

        Write-Log "Committed: $commitMsg"
        $pushOut = git push origin main 2>&1 | Out-String
        if ($LASTEXITCODE -eq 0) {
            Write-Log "Pushed to GitHub successfully."
        } else {
            Write-Log "Push failed (saved locally, will retry on next save): $($pushOut.Trim())"
        }
    }
} finally {
    if ($hasHandle) {
        $mutex.ReleaseMutex()
    }
    $mutex.Dispose()
}
