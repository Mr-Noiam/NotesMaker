# Gmail Profile Setup Script for Windows
# Run this to login to Gmail and save the Chrome profile

Write-Host "=============================================="
Write-Host "GMAIL PROFILE SETUP"
Write-Host "=============================================="
Write-Host ""
Write-Host "This will open a Chrome browser window."
Write-Host ""
Write-Host "You need to:"
Write-Host "  1. Login to the bot's Gmail account"
Write-Host "  2. Go to meet.google.com and grant mic/camera permissions"
Write-Host "  3. Close the browser window when done"
Write-Host ""
Write-Host "The profile will be saved automatically."
Write-Host ""

# Create profile directory
$ProfileDir = Join-Path $PSScriptRoot "..\data\chrome-profile"
New-Item -ItemType Directory -Force -Path $ProfileDir | Out-Null
$ProfileDir = (Resolve-Path $ProfileDir).Path

Write-Host "Profile will be saved to: $ProfileDir"
Write-Host ""

Read-Host "Press Enter to open Chrome"

# Find Chrome
$ChromePaths = @(
    "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
    "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
    "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe"
)

$ChromePath = $null
foreach ($path in $ChromePaths) {
    if (Test-Path $path) {
        $ChromePath = $path
        break
    }
}

if (-not $ChromePath) {
    Write-Host "ERROR: Chrome not found. Please install Chrome."
    exit 1
}

Write-Host "Using Chrome at: $ChromePath"
Write-Host ""
Write-Host "Opening Chrome... Login to Gmail, then close the browser."
Write-Host ""

# Launch Chrome
Start-Process -FilePath $ChromePath -ArgumentList @(
    "--user-data-dir=$ProfileDir",
    "--no-first-run",
    "--no-default-browser-check",
    "https://accounts.google.com"
) -Wait

Write-Host ""
Write-Host "=============================================="
Write-Host "Profile saved!"
Write-Host "=============================================="
Write-Host ""
Write-Host "Next steps:"
Write-Host "  1. Run: docker-compose up -d"
Write-Host "  2. The bot will use this saved Gmail session"
Write-Host ""
