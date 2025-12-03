# check_handlers.py
import sys
import os
from pathlib import Path

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

print(f"📁 Текущая директория: {os.getcwd()}")
print(f"📁 Путь проекта: {project_root}")
print()

# Проверяем наличие файлов
files_to_check = [
    "handlers/__init__.py",
    "handlers/ai_advice_handlers.py",
    "bot/core/handlers.py",
    "config/settings.py"
]

print("🔍 Проверка файлов:")
for file in files_to_check:
    file_path = project_root / file
    if file_path.exists():
        print(f"✅ {file}")

        # Для handlers проверяем содержимое
        if "handlers" in file and file != "handlers/__init__.py":
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    first_line = f.readline().strip()
                    print(f"   📝 Первая строка: {first_line[:50]}...")
            except:
                pass
    else:
        print(f"❌ {file} - НЕ НАЙДЕН!")

print("\n📦 Проверка импортов...")

try:
    from handlers import get_all_routers

    print("✅ Импорт get_all_routers успешен")

    routers = get_all_routers()
    print(f"📊 Всего роутеров: {len(routers)}")

    for i, router in enumerate(routers, 1):
        router_name = router.__class__.__name__
        print(f"{i}. {router_name}")

        # Проверяем специально AI
        if 'ai' in router_name.lower() or 'advice' in router_name.lower():
            print(f"   🤖 ЭТО AI ОБРАБОТЧИК!")
            print(f"   📍 Источник: {router.__module__}")

except ImportError as e:
    print(f"❌ Ошибка импорта: {e}")

    # Проверяем handlers/__init__.py
    print("\n🔍 Проверка handlers/__init__.py:")
    init_path = project_root / "handlers" / "__init__.py"
    if init_path.exists():
        with open(init_path, 'r', encoding='utf-8') as f:
            content = f.read()
            if "ai_advice_handlers" in content:
                print("✅ ai_advice_handlers упоминается в __init__.py")
            else:
                print("❌ ai_advice_handlers НЕ упоминается в __init__.py")
    else:
        print("❌ handlers/__init__.py не найден")

except Exception as e:
    print(f"❌ Другая ошибка: {e}")

print("\n🎯 Проверка AI обработчика напрямую...")
try:
    import importlib

    # Пытаемся импортировать напрямую
    ai_module = importlib.import_module('handlers.ai_advice_handlers')
    print("✅ Модуль handlers.ai_advice_handlers найден")

    if hasattr(ai_module, 'router'):
        print("✅ router найден в модуле")

        # Проверяем обработчики
        router = ai_module.router

        # Проверяем обработчики сообщений
        if hasattr(router, 'message') and hasattr(router.message, 'handlers'):
            msg_count = len(router.message.handlers)
            print(f"✅ Обработчиков сообщений: {msg_count}")

            # Выводим фильтры
            for handler in router.message.handlers[:3]:  # Первые 3
                if hasattr(handler, 'filters'):
                    filters = handler.filters
                    print(f"   🎯 Фильтр: {filters}")

        # Проверяем обработчики callback
        if hasattr(router, 'callback_query') and hasattr(router.callback_query, 'handlers'):
            cb_count = len(router.callback_query.handlers)
            print(f"✅ Обработчиков callback: {cb_count}")

    else:
        print("❌ router НЕ найден в модуле")

except ImportError as e:
    print(f"❌ Не удалось импортировать ai_advice_handlers: {e}")

    # Проверяем существование файла
    ai_file = project_root / "handlers" / "ai_advice_handlers.py"
    if ai_file.exists():
        print(f"✅ Файл существует: {ai_file}")
        print("Проблема в импорте. Проверьте синтаксис файла.")
    else:
        print(f"❌ Файл не существует: {ai_file}")
        print("Создайте файл handlers/ai_advice_handlers.py")

print("\n" + "=" * 50)
print("💡 РЕКОМЕНДАЦИИ:")
print("1. Убедитесь что handlers/ai_advice_handlers.py существует")
print("2. Проверьте что в handlers/__init__.py он добавлен в handler_files")
print("3. Убедитесь что в файле есть router = Router()")
print("=" * 50)