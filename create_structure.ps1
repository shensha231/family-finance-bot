# create_structure.ps1
Write-Host " Создание структуры проекта..." -ForegroundColor Green
Write-Host ""

# Проверяем текущую структуру
Write-Host " Текущая структура:" -ForegroundColor Cyan
Get-ChildItem -Recurse -Filter "__init__.py" | ForEach-Object {
    Write-Host "   /" -ForegroundColor Green
}

Write-Host ""
Write-Host " Создаем недостающие файлы..." -ForegroundColor Yellow

# Создаем недостающие __init__.py файлы
$packages = @(
    "bot",
    "handlers",
    "handlers/transactions", 
    "handlers/analysis",
    "handlers/family",
    "handlers/goals",
    "handlers/ai",
    "services",
    "utils",
    "tests"
)

foreach ($package in $packages) {
    $initFile = "$package/__init__.py"
    
    if (-not (Test-Path $initFile)) {
        # Создаем директорию если нет
        $null = New-Item -ItemType Directory -Force -Path $package
        
        # Создаем __init__.py
        "# $package package" | Out-File -FilePath $initFile -Encoding UTF8
        Write-Host "   Создан: $initFile" -ForegroundColor Green
    }
}

Write-Host ""
Write-Host " Структура проекта готова!" -ForegroundColor Cyan
Write-Host " Запустите: python test_bot.py" -ForegroundColor Magenta
