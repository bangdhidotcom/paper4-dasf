# sync.ps1 — perbarui mirror Windows E:\paper-4\research\code\aqua-sim-ng dari GitHub.
# Pakai: powershell -File E:\paper-4\research\code\sync.ps1
$ErrorActionPreference = "Stop"
$repo = "E:\paper-4\research\code\aqua-sim-ng"
$env:GIT_TERMINAL_PROMPT = "0"

Push-Location $repo
try {
    $before = git rev-parse HEAD
    git fetch origin
    git merge --ff-only origin/master
    $after = git rev-parse HEAD
    if ($before -eq $after) {
        Write-Host "SUDAH-SAMA: mirror tidak berubah ($($after.Substring(0,7)))."
    } else {
        Write-Host "SYNC_OK: $($before.Substring(0,7)) -> $($after.Substring(0,7))"
    }
    Write-Host "Commit terakhir mirror: $(git log --oneline -1)"
} finally {
    Pop-Location
}
