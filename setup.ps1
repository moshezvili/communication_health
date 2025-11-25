# Installation and Setup Script
# Run this in PowerShell after navigating to c:\dev\varolio

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Communication Health Analyzer - Setup" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Check Python version
Write-Host "Checking Python version..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
Write-Host "Found: $pythonVersion" -ForegroundColor Green

# Create virtual environment
Write-Host "`nCreating virtual environment..." -ForegroundColor Yellow
if (Test-Path "venv") {
    Write-Host "Virtual environment already exists" -ForegroundColor Green
} else {
    python -m venv venv
    Write-Host "Virtual environment created" -ForegroundColor Green
}

# Activate virtual environment
Write-Host "`nActivating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1
Write-Host "Virtual environment activated" -ForegroundColor Green

# Upgrade pip
Write-Host "`nUpgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip

# Install package
Write-Host "`nInstalling communication-health package..." -ForegroundColor Yellow
pip install -e .
Write-Host "Package installed" -ForegroundColor Green

# Check for .env file
Write-Host "`nChecking configuration..." -ForegroundColor Yellow
if (Test-Path ".env") {
    Write-Host ".env file found" -ForegroundColor Green
} else {
    Write-Host ".env file not found - creating from template..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "Created .env file - PLEASE ADD YOUR OPENAI_API_KEY" -ForegroundColor Red
}

# Verify installation
Write-Host "`nVerifying installation..." -ForegroundColor Yellow
$verifyOutput = comm-health version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "CLI tool working: $verifyOutput" -ForegroundColor Green
} else {
    Write-Host "Note: CLI may require API key configuration" -ForegroundColor Yellow
}

# Final instructions
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "========================================`n" -ForegroundColor Cyan

Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Edit .env and add your OPENAI_API_KEY" -ForegroundColor White
Write-Host "2. Run tests: pytest" -ForegroundColor White
Write-Host "3. Try example: comm-health analyze examples\sample_meeting.txt" -ForegroundColor White
Write-Host "4. Start API server: uvicorn communication_health.api.fastapi_app:app --reload" -ForegroundColor White
Write-Host "`nSee QUICKSTART.md for detailed usage instructions`n" -ForegroundColor Cyan
