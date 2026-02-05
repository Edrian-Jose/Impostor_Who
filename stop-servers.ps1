# Stop Impostor Who? servers
# Kills processes running on ports 8080 (backend) and 5173 (frontend)

Write-Host "Stopping Impostor Who? servers..." -ForegroundColor Cyan

# Find and kill process on port 8080 (backend)
$port8080 = Get-NetTCPConnection -LocalPort 8080 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique
if ($port8080) {
    foreach ($processId in $port8080) {
        Write-Host "Killing backend process (PID: $processId) on port 8080..." -ForegroundColor Yellow
        Stop-Process -Id $processId -Force -ErrorAction SilentlyContinue
    }
    Write-Host "Backend stopped." -ForegroundColor Green
} else {
    Write-Host "No process found on port 8080" -ForegroundColor Gray
}

# Find and kill process on port 5173 (frontend)
$port5173 = Get-NetTCPConnection -LocalPort 5173 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique
if ($port5173) {
    foreach ($processId in $port5173) {
        Write-Host "Killing frontend process (PID: $processId) on port 5173..." -ForegroundColor Yellow
        Stop-Process -Id $processId -Force -ErrorAction SilentlyContinue
    }
    Write-Host "Frontend stopped." -ForegroundColor Green
} else {
    Write-Host "No process found on port 5173" -ForegroundColor Gray
}

Write-Host "`nAll servers stopped." -ForegroundColor Green
