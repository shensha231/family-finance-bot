# check_and_fix.py
import os
import glob

print(" Проверка структуры проекта...")

# Все необходимые папки с __init__.py
required_packages = [
    ("config", True),
    ("database", True),
    ("database/migrations", True),
    ("bot", True),
    ("bot/core", True), 
    ("bot/keyboards", True),
    ("handlers", True),
    ("handlers/transactions", True),
    ("handlers/analysis", True),
    ("handlers/family", True),
    ("handlers/goals", True),
    ("handlers/ai", True),
    ("services", True),
    ("utils", True),
    ("tests", True),
]

print("\n Проверка __init__.py файлов:")

for package, needs_init in required_packages:
    init_correct = os.path.join(package, '__init__.py')
    init_wrong = os.path.join(package, 'init.py')
    
    if os.path.exists(init_correct):
        print(f"   {init_correct}")
    elif os.path.exists(init_wrong):
        # Переименовываем
        os.rename(init_wrong, init_correct)
        print(f"   {init_wrong} -> {init_correct}")
    elif needs_init:
        # Создаем новый
        os.makedirs(package, exist_ok=True)
        with open(init_correct, 'w', encoding='utf-8') as f:
            f.write(f"# {package} package\n")
        print(f"   Создан: {init_correct}")

# Проверяем содержимое handlers/__init__.py
print("\n Проверка handlers/__init__.py:")
handlers_init = "handlers/__init__.py"
if os.path.exists(handlers_init):
    with open(handlers_init, 'r', encoding='utf-8') as f:
        content = f.read()
    
    if 'get_all_routers' in content:
        print(f"   {handlers_init} - правильное содержимое")
    else:
        # Исправляем содержимое
        correct_content = '''from aiogram import Router
from .start import router as start_router
from .transactions import router as transactions_router
from .analysis import router as analysis_router
from .family import router as family_router
from .goals import router as goals_router
from .ai import router as ai_router

def get_all_routers() -> list:
    """Получить все роутеры"""
    return [
        start_router,
        transactions_router,
        analysis_router,
        family_router,
        goals_router,
        ai_router
    ]

__all__ = ['get_all_routers']
'''
        with open(handlers_init, 'w', encoding='utf-8') as f:
            f.write(correct_content)
        print(f"   {handlers_init} - исправлено содержимое")
else:
    # Создаем handlers/__init__.py
    os.makedirs("handlers", exist_ok=True)
    correct_content = '''from aiogram import Router
from .start import router as start_router
from .transactions import router as transactions_router
from .analysis import router as analysis_router
from .family import router as family_router
from .goals import router as goals_router
from .ai import router as ai_router

def get_all_routers() -> list:
    """Получить все роутеры"""
    return [
        start_router,
        transactions_router,
        analysis_router,
        family_router,
        goals_router,
        ai_router
    ]

__all__ = ['get_all_routers']
'''
    with open(handlers_init, 'w', encoding='utf-8') as f:
        f.write(correct_content)
    print(f"   Создан: {handlers_init}")

print("\n" + "="*50)
print(" Структура проекта проверена и исправлена!")
print(" Запустите тест: python test_bot.py")
