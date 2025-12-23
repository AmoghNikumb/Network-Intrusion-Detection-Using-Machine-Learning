# Setup script to install Wireshark/TShark on Windows
# Run as Administrator: Right-click PowerShell > Run as Administrator
# Then: Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
#       .\setup_wireshark.ps1

Write-Host "================================================" -ForegroundColor Green
Write-Host "NIDS Dashboard - Wireshark Setup" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Green

# Check if running as admin
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] 'Administrator')
if (-not $isAdmin) {
    Write-Host "❌ This script must run as Administrator!" -ForegroundColor Red
    Write-Host "Please right-click PowerShell and select 'Run as Administrator'" -ForegroundColor Yellow
    exit 1
}

Write-Host "`n📦 Checking Wireshark installation..." -ForegroundColor Cyan

# Check if tshark exists
$tsharkPath = Get-Command tshark -ErrorAction SilentlyContinue
if ($tsharkPath) {
    Write-Host "✅ TShark already installed at: $($tsharkPath.Source)" -ForegroundColor Green
    Write-Host "Version:"
    tshark -v | Select-Object -First 1
    exit 0
}

Write-Host "❌ TShark not found" -ForegroundColor Red
Write-Host "`n📥 Installing Wireshark via winget..." -ForegroundColor Yellow

try {
    winget install --id=WiresharkFoundation.Wireshark -e
    Write-Host "`n✅ Wireshark installation started!" -ForegroundColor Green
    Write-Host "⏳ Please wait for the installer to complete..." -ForegroundColor Yellow
    Write-Host "⏳ Then restart PowerShell and run: tshark -v" -ForegroundColor Yellow
} catch {
    Write-Host "❌ Failed to install via winget: $_" -ForegroundColor Red
    Write-Host "`n💡 Manual install options:" -ForegroundColor Cyan
    Write-Host "  1. Download from: https://www.wireshark.org/download/" -ForegroundColor White
    Write-Host "  2. Or use Chocolatey: choco install wireshark" -ForegroundColor White
    exit 1
}
