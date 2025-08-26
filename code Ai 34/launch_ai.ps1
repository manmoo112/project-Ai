# Master AI Launcher - PowerShell Script
Write-Host "🤖 Starting Master AI Launcher..." -ForegroundColor Cyan
python master_ai_launcher.py
Write-Host "Press any key to continue..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
