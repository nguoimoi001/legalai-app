# Script khởi động tất cả services cho Legal AI

Write-Host "`n" -NoNewline
Write-Host "="*80 -ForegroundColor Cyan
Write-Host "  LEGAL AI - KHỞI ĐỘNG TẤT CẢ SERVICES" -ForegroundColor Green
Write-Host "="*80 -ForegroundColor Cyan

# Kiểm tra Ollama
Write-Host "`n[1/3] Kiểm tra Ollama..." -ForegroundColor Yellow
try {
    $ollamaCheck = Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -ErrorAction Stop
    Write-Host "  ✓ Ollama đang chạy" -ForegroundColor Green
    Write-Host "  Models:" -ForegroundColor Gray
    $ollamaCheck.models | ForEach-Object {
        Write-Host "    - $($_.name)" -ForegroundColor Gray
    }
} catch {
    Write-Host "  ✗ Ollama chưa chạy" -ForegroundColor Red
    Write-Host "  Đang khởi động Ollama..." -ForegroundColor Yellow
    Start-Process "ollama" -ArgumentList "serve" -WindowStyle Hidden
    Start-Sleep -Seconds 3
    Write-Host "  ✓ Ollama đã khởi động" -ForegroundColor Green
}

# Khởi động Backend
Write-Host "`n[2/3] Khởi động Backend API..." -ForegroundColor Yellow
$backendPath = Join-Path $PSScriptRoot "backend"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$backendPath'; python main.py" -WindowStyle Normal
Start-Sleep -Seconds 3

# Kiểm tra Backend
try {
    $backendCheck = Invoke-RestMethod -Uri "http://localhost:8000/api/ai/health" -ErrorAction Stop
    Write-Host "  ✓ Backend API đang chạy" -ForegroundColor Green
    Write-Host "  Status: $($backendCheck.status)" -ForegroundColor Gray
    Write-Host "  Model: $($backendCheck.model)" -ForegroundColor Gray
} catch {
    Write-Host "  ⚠ Backend đang khởi động, vui lòng đợi..." -ForegroundColor Yellow
}

# Khởi động Flutter Web
Write-Host "`n[3/3] Khởi động Flutter Web..." -ForegroundColor Yellow
$flutterPath = Join-Path $PSScriptRoot "frontend"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$flutterPath'; flutter run -d chrome --web-port 5000" -WindowStyle Normal

Write-Host "`n" -NoNewline
Write-Host "="*80 -ForegroundColor Cyan
Write-Host "  ✅ TẤT CẢ SERVICES ĐANG KHỞI ĐỘNG" -ForegroundColor Green
Write-Host "="*80 -ForegroundColor Cyan

Write-Host "`n📋 THÔNG TIN SERVICES:" -ForegroundColor Yellow
Write-Host "  • Backend API:  http://localhost:8000" -ForegroundColor White
Write-Host "  • API Docs:     http://localhost:8000/docs" -ForegroundColor White
Write-Host "  • Frontend:     http://localhost:5000" -ForegroundColor White

Write-Host "`n💡 HƯỚNG DẪN:" -ForegroundColor Yellow
Write-Host "  1. Đợi Flutter Web mở trình duyệt (30-60 giây)" -ForegroundColor White
Write-Host "  2. Đăng nhập vào hệ thống" -ForegroundColor White
Write-Host "  3. Upload hợp đồng và phân tích" -ForegroundColor White
Write-Host "  4. Đợi AI phân tích (30-60 giây)" -ForegroundColor White

Write-Host "`n⚠️  LƯU Ý:" -ForegroundColor Yellow
Write-Host "  • Không đóng các cửa sổ PowerShell đã mở" -ForegroundColor White
Write-Host "  • Nếu lỗi, xem file FIX_AI_UNAVAILABLE.md" -ForegroundColor White
Write-Host "  • Nhấn Ctrl+C trong cửa sổ PowerShell để dừng service" -ForegroundColor White

Write-Host "`n" -NoNewline
Write-Host "="*80 -ForegroundColor Cyan
Write-Host ""

# Đợi user
Write-Host "Nhấn Enter để mở trình duyệt..." -ForegroundColor Cyan
Read-Host

# Mở trình duyệt
Start-Process "http://localhost:5000"

Write-Host "`n✅ Đã mở trình duyệt!" -ForegroundColor Green
Write-Host "Nếu trang chưa load, đợi thêm 30 giây và refresh (F5)`n" -ForegroundColor Yellow
