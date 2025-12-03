# test_ai_basic.py
import sys
from pathlib import Path

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

print("🔍 ПРОВЕРКА AI В БОТЕ")
print("=" * 50)

# 1. Проверяем настройки
print("\n1. Проверка настроек AI:")
try:
    from config.settings import settings

    print(f"   ✅ Настройки загружены")
    print(f"   🤖 DEEPSEEK_API_KEY: {'ЕСТЬ' if settings.DEEPSEEK_API_KEY else 'НЕТ'}")
    if settings.DEEPSEEK_API_KEY:
        print(f"      Ключ: {settings.DEEPSEEK_API_KEY[:15]}...")
    print(f"   🤖 AI_ENABLED: {settings.AI_ENABLED}")
except Exception as e:
    print(f"   ❌ Ошибка: {e}")

# 2. Проверяем AI сервис
print("\n2. Проверка AI сервиса:")
try:
    from services.ai_advisor import AIFinancialAdvisor

    print(f"   ✅ AIFinancialAdvisor найден")

    advisor = AIFinancialAdvisor()
    print(f"   🤖 AI включен: {advisor.enabled}")

    if advisor.enabled:
        print("   🎉 AI ГОТОВ К РАБОТЕ!")
    else:
        print("   ⚠️ AI отключен (нет API ключа)")
except Exception as e:
    print(f"   ❌ Ошибка: {e}")

# 3. Проверяем обработчики AI
print("\n3. Проверка AI обработчиков:")
try:
    from handlers.ai_advice_handlers import router as ai_router

    print(f"   ✅ AI роутер найден")

    # Проверяем обработчики
    handlers_count = 0
    if hasattr(ai_router, 'message'):
        handlers_count += len(ai_router.message.handlers)
    if hasattr(ai_router, 'callback_query'):
        handlers_count += len(ai_router.callback_query.handlers)

    print(f"   📊 Обработчиков: {handlers_count}")

    # Показываем команды
    print("   🎮 Доступные команды:")
    for handler in ai_router.message.handlers:
        if hasattr(handler, 'filters'):
            filters = handler.filters
            if hasattr(filters, '__str__'):
                filter_str = str(filters)
                if 'Command' in filter_str:
                    print(f"      /ai - AI помощник")

except Exception as e:
    print(f"   ❌ Ошибка: {e}")

# 4. Тест API ключа
print("\n4. Тест API ключа DeepSeek:")
if settings.DEEPSEEK_API_KEY and settings.DEEPSEEK_API_KEY.startswith('sk-'):
    try:
        import openai

        openai.api_key = settings.DEEPSEEK_API_KEY
        openai.api_base = "https://api.deepseek.com"

        print(f"   ✅ OpenAI версия: {openai.__version__}")
        print(f"   🔗 API Base: {openai.api_base}")
        print(f"   🔑 Ключ: {settings.DEEPSEEK_API_KEY[:10]}...")

        # Быстрый тестовый запрос
        print("   🧪 Тестовый запрос...")
        response = openai.ChatCompletion.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": "Ответь просто 'OK' если работаешь"}],
            max_tokens=5
        )

        answer = response['choices'][0]['message']['content']
        print(f"   ✅ API работает! Ответ: {answer}")

    except Exception as e:
        print(f"   ❌ Ошибка API: {e}")
else:
    print("   ⚠️ API ключ не настроен")

print("\n" + "=" * 50)
print("🎯 ИТОГ:")
if settings.DEEPSEEK_API_KEY and settings.DEEPSEEK_API_KEY.startswith('sk-'):
    print("✅ AI НАСТРОЕН в вашем боте!")
    print("   Используйте команду: /ai")
    print("   Или кнопку: 🤖 AI Советы")
else:
    print("❌ AI НЕ НАСТРОЕН в вашем боте")
    print("   Нужно добавить API ключ в .env файл")

print("=" * 50)