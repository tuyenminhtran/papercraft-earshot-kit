# Setup script for Papercraft + Earshot Kit (Windows PowerShell)
param(
  [string]$VenvPath = "$PSScriptRoot\..\.venv"
)

Write-Host "=== Checking ffmpeg ===" -ForegroundColor Cyan
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
  Write-Warning "ffmpeg not found in PATH! Install via: winget install Gyan.FFmpeg"
} else {
  ffmpeg -version | Select-Object -First 1
}

Write-Host "=== Creating Python venv at $VenvPath ===" -ForegroundColor Cyan
if (Get-Command uv -ErrorAction SilentlyContinue) {
  uv venv $VenvPath
  uv pip install --python "$VenvPath\Scripts\python.exe" -r "$PSScriptRoot\requirements.txt"
} else {
  python -m venv $VenvPath
  & "$VenvPath\Scripts\pip.exe" install --upgrade pip
  & "$VenvPath\Scripts\pip.exe" install -r "$PSScriptRoot\requirements.txt"
}

Write-Host "=== Installing Playwright Chromium ===" -ForegroundColor Cyan
& "$VenvPath\Scripts\python.exe" -m playwright install chromium

Write-Host "=== Verifying earshot ===" -ForegroundColor Cyan
& "$VenvPath\Scripts\earshot.exe" sounds --family water | Select-Object -First 5

Write-Host "`nDONE! Ready to build papercraft videos." -ForegroundColor Green
