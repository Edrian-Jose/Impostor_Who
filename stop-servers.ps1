# Stop Impostor Who? servers
# Kills processes running on ports 3000 (backend) and 3001 (frontend)

Write-Host "Stopping Impostor Who? servers..." -ForegroundColor Cyan

# Find and kill process on port 3000 (backend)
$port3000 = Get-NetTCPConnection -LocalPort 3000 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique
if ($port3000) {
    foreach ($processId in $port3000) {
        Write-Host "Killing backend process (PID: $processId) on port 3000..." -ForegroundColor Yellow
        Stop-Process -Id $processId -Force -ErrorAction SilentlyContinue
    }
    Write-Host "Backend stopped." -ForegroundColor Green
} else {
    Write-Host "No process found on port 3000" -ForegroundColor Gray
}

# Find and kill process on port 3001 (frontend)
$port3001 = Get-NetTCPConnection -LocalPort 3001 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique
if ($port3001) {
    foreach ($processId in $port3001) {
        Write-Host "Killing frontend process (PID: $processId) on port 3001..." -ForegroundColor Yellow
        Stop-Process -Id $processId -Force -ErrorAction SilentlyContinue
    }
    Write-Host "Frontend stopped." -ForegroundColor Green
} else {
    Write-Host "No process found on port 3001" -ForegroundColor Gray
}

Write-Host "`nAll servers stopped." -ForegroundColor Green
