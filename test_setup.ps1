# Script test setup sau khi tách repo

Write-Host "`n=== LegalAI Setup Test ===" -ForegroundColor Cyan
Write-Host ""

$errors = @()
$warnings = @()

# Test 1: Check Python
Write-Host "[1/8] Checking Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "  OK: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "  ERROR: Python not found" -ForegroundColor Red
    $errors += "Python not installed"
}

# Test 2: Check Flutter
Write-Host "`n[2/8] Checking Flutter..." -ForegroundColor Yellow
try {
    $flutterVersion = flutter --version 2>&1 | Select-Object -First 1
    Write-Host "  OK: $flutterVersion" -ForegroundColor Green
} catch {
    Write-Host "  ERROR: Flutter not found" -ForegroundColor Red
    $errors += "Flutter not installed"
}

# Test 3: Check Backend files
Write-Host "`n[3/8] Checking Backend files..." -ForegroundColor Yellow
$backendFiles = @("backend/main.py", "backend/requirements.txt", "backend/.env")
foreach ($file in $backendFiles) {
    if (Test-Path $file) {
        Write-Host "  OK: $file exists" -ForegroundColor Green
    } else {
        Write-Host "  WARNING: $file missing" -ForegroundColor Yellow
        $warnings += "$file missing"
    }
}

# Test 4: Check Frontend files
Write-Host "`n[4/8] Checking Frontend files..." -ForegroundColor Yellow
$frontendFiles = @("frontend/pubspec.yaml", "frontend/lib/main.dart")
foreach ($file in $frontendFiles) {
    if (Test-Path $file) {
        Write-Host "  OK: $file exists" -ForegroundColor Green
    } else {
        Write-Host "  ERROR: $file missing" -ForegroundColor Red
        $errors += "$file missing"
    }
}

# Test 5: Check .gitignore
Write-Host "`n[5/8] Checking .gitignore..." -ForegroundColor Yellow
if (Test-Path ".gitignore") {
    $gitignoreContent = Get-Content ".gitignore" -Raw
    if ($gitignoreContent -match "backend/\.env") {
        Write-Host "  OK: .gitignore configured correctly" -ForegroundColor Green
    } else {
        Write-Host "  WARNING: .gitignore may need updates" -ForegroundColor Yellow
        $warnings += ".gitignore incomplete"
    }
} else {
    Write-Host "  ERROR: .gitignore missing" -ForegroundColor Red
    $errors += ".gitignore missing"
}

# Test 6: Check start script
Write-Host "`n[6/8] Checking start script..." -ForegroundColor Yellow
if (Test-Path "start_all_services.ps1") {
    $scriptContent = Get-Content "start_all_services.ps1" -Raw
    if ($scriptContent -match "frontend") {
        Write-Host "  OK: start_all_services.ps1 updated for frontend" -ForegroundColor Green
    } else {
        Write-Host "  WARNING: start_all_services.ps1 may need updates" -ForegroundColor Yellow
        $warnings += "start script not updated"
    }
} else {
    Write-Host "  ERROR: start_all_services.ps1 missing" -ForegroundColor Red
    $errors += "start script missing"
}

# Test 7: Check API config
Write-Host "`n[7/8] Checking API config..." -ForegroundColor Yellow
if (Test-Path "frontend/lib/core/config/api_config.dart") {
    $apiConfig = Get-Content "frontend/lib/core/config/api_config.dart" -Raw
    if ($apiConfig -match "8000") {
        Write-Host "  OK: API config points to port 8000" -ForegroundColor Green
    } else {
        Write-Host "  WARNING: API config may need updates" -ForegroundColor Yellow
        $warnings += "API config port mismatch"
    }
} else {
    Write-Host "  ERROR: API config missing" -ForegroundColor Red
    $errors += "API config missing"
}

# Test 8: Check database connection
Write-Host "`n[8/8] Checking database..." -ForegroundColor Yellow
if (Test-Path "backend/.env") {
    Write-Host "  OK: .env file exists" -ForegroundColor Green
    Write-Host "  INFO: Database connection needs manual verification" -ForegroundColor Gray
} else {
    Write-Host "  WARNING: .env file missing" -ForegroundColor Yellow
    Write-Host "  ACTION: Copy .env.example to .env and configure" -ForegroundColor Yellow
    $warnings += ".env file missing"
}

# Summary
Write-Host "`n=== Summary ===" -ForegroundColor Cyan
Write-Host ""

if ($errors.Count -eq 0 -and $warnings.Count -eq 0) {
    Write-Host "SUCCESS: All checks passed!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Yellow
    Write-Host "  1. Configure backend/.env with your credentials" -ForegroundColor Gray
    Write-Host "  2. Run: .\start_all_services.ps1" -ForegroundColor Gray
    Write-Host "  3. Or manually start backend and frontend" -ForegroundColor Gray
} else {
    if ($errors.Count -gt 0) {
        Write-Host "ERRORS ($($errors.Count)):" -ForegroundColor Red
        foreach ($error in $errors) {
            Write-Host "  - $error" -ForegroundColor Red
        }
    }
    
    if ($warnings.Count -gt 0) {
        Write-Host "`nWARNINGS ($($warnings.Count)):" -ForegroundColor Yellow
        foreach ($warning in $warnings) {
            Write-Host "  - $warning" -ForegroundColor Yellow
        }
    }
    
    Write-Host "`nPlease fix the issues above before running the application." -ForegroundColor Yellow
}

Write-Host ""
