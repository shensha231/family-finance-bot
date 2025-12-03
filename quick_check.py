# quick_check.py
import os

print("🔍 Быстрая проверка проекта...\n")

# Критически важные файлы
critical_files = [
    ("main.py", True),
    ("config/__init__.py", True),
    ("config/settings.py", True),
    ("database/__init__.py", True),
    ("database/db.py", True),
    ("database/models.py", True),
    ("bot/core/__init__.py", True),
    ("bot/core/handlers.py", True),
    ("services/__init__.py", True),
    ("services/ai_service.py", True),
    ("handlers/__init__.py", True),  # ЭТОТ ОЧЕНЬ ВАЖЕН!
]

missing = []
for file_path, is_critical in critical_files:
    if os.path.exists(file_path):
        status = "✅" if is_critical else "📁"
        print(f"{status} {file_path}")
    else:
        status = "❌" if is_critical else "⚠️"
        print(f"{status} {file_path} - ОТСУТСТВУЕТ!")
        if is_critical:
            missing.append(file_path)

print(f"\n{'🎉 Все файлы на месте!' if not missing else '⚠️ Отсутствуют файлы:'}")
for file in missing:
    print(f"  • {file}")

if not missing:
    print("\n🚀 Запускайте тест:")
    print("python test_bot.py")
else:
    print("\n🔧 Необходимо создать недостающие файлы")
