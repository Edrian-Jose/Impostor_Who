# Start Impostor Who? servers
# Starts both backend (port 8080) and frontend (port 5173)

Write-Host "Starting Impostor Who? servers..." -ForegroundColor Cyan
Write-Host ""

# Get repository root
$repoRoot = $PSScriptRoot

# Check backend dependencies
if (-not (Test-Path "$repoRoot\backend\requirements.txt")) {
    Write-Host "ERROR: Backend not set up." -ForegroundColor Red
    exit 1
}

# Install frontend dependencies if needed
if (-not (Test-Path "$repoRoot\frontend\node_modules")) {
    Write-Host "Installing frontend dependencies..." -ForegroundColor Yellow
    Push-Location "$repoRoot\frontend"
    npm install
    Pop-Location
}

# Start backend in new window
Write-Host "Starting backend server on port 8080..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$repoRoot\backend'; python main.py"

Start-Sleep -Seconds 3

# Start frontend in new window
Write-Host "Starting frontend server on port 5173..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$repoRoot\frontend'; npm run dev"

Start-Sleep -Seconds 3

# Display info
Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "  Impostor Who? Servers Started!" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Backend:  http://localhost:8080" -ForegroundColor Yellow
Write-Host "Frontend: http://localhost:5173" -ForegroundColor Yellow
Write-Host ""

# Get local IP
try {
    $adapter = Get-NetAdapter | Where-Object {$_.Status -eq "Up" -and ($_.Name -like "*Wi-Fi*" -or $_.Name -like "*Ethernet*")} | Select-Object -First 1
    if ($adapter) {
        $localIP = (Get-NetIPAddress -InterfaceIndex $adapter.ifIndex -AddressFamily IPv4 | Where-Object {$_.IPAddress -like "192.168.*" -or $_.IPAddress -like "10.*"}).IPAddress
        if ($localIP) {
            Write-Host "Share with friends: http://$localIP:5173" -ForegroundColor Cyan
        }
    }
} catch {
    Write-Host "Share with friends: http://[YOUR_LOCAL_IP]:5173" -ForegroundColor Cyan
}

Write-Host ""
Write-Host "To stop servers, run: .\stop-servers.ps1" -ForegroundColor Gray
Write-Host "Two PowerShell windows opened - close them to stop servers" -ForegroundColor Gray
Write-Host ""
