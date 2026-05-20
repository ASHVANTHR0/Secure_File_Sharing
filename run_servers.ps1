param(
    [string]$Root = (Get-Location).Path,
    [int]$BackendPort  = 8000,
    [int]$FrontendPort = 3000
)

$currentPath = $env:PATH

function Stop-ServerPort([int]$Port) {
    (netstat -ano 2>$null) | ForEach-Object {
        if ($_ -match ":$Port\s+.*LISTENING\s+(\d+)") {
            try { Stop-Process -Id $Matches[1] -Force -ErrorAction Stop } catch {}
        }
    }
}

Clear-Host
Write-Host ""
Write-Host "  =============================================" -ForegroundColor Cyan
Write-Host "        SECURE FILE SHARING SYSTEM" -ForegroundColor Cyan
Write-Host "  =============================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "  [BACKEND]   http://localhost:$BackendPort" -ForegroundColor Green
Write-Host "  [DOCS]      http://localhost:$BackendPort/docs" -ForegroundColor Green
Write-Host "  [FRONTEND]  http://localhost:$FrontendPort" -ForegroundColor Magenta
Write-Host ""
Write-Host "  Ctrl+C to stop all servers" -ForegroundColor Yellow
Write-Host "  =============================================" -ForegroundColor Cyan
Write-Host ""

$bJob = Start-Job -ScriptBlock {
    param($r, $p, $path)
    $env:PATH           = $path
    $env:PYTHONPATH     = $r
    $env:PYTHONUNBUFFERED = "1"
    Set-Location $r
    py -m uvicorn backend.main:app --host 0.0.0.0 --port $p --reload 2>&1
} -ArgumentList $Root, $BackendPort, $currentPath

$fJob = Start-Job -ScriptBlock {
    param($r, $p, $path)
    $env:PATH = $path
    Set-Location "$r\frontend"
    npx vite --port $p 2>&1
} -ArgumentList $Root, $FrontendPort, $currentPath

try {
    while ($true) {
        foreach ($line in (Receive-Job $bJob 2>$null)) {
            if ($line) { Write-Host "[BACKEND]  $line" -ForegroundColor Cyan }
        }
        foreach ($line in (Receive-Job $fJob 2>$null)) {
            if ($line) { Write-Host "[FRONTEND] $line" -ForegroundColor Magenta }
        }
        Start-Sleep -Milliseconds 200
    }
} finally {
    Write-Host ""
    Write-Host "  Stopping servers..." -ForegroundColor Yellow
    Stop-Job  $bJob, $fJob -ErrorAction SilentlyContinue
    Remove-Job $bJob, $fJob -Force -ErrorAction SilentlyContinue
    Stop-ServerPort $BackendPort
    Stop-ServerPort $FrontendPort
    Write-Host "  Servers stopped." -ForegroundColor Red
}
