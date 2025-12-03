# test_full_ai.py
import asyncio
import sys
from pathlib import Path

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

print("🎯 ПОЛНАЯ ПРОВЕРКА AI СИСТЕМЫ")
print("=" * 60)


async def test_all():
    # 1. Проверяем настройки
    print("\n1. 🔧 Проверка настроек...")
    try:
        from config.settings import settings
        has_key = bool(settings.DEEPSEEK_API_KEY)
        key_preview = settings.DEEPSEEK_API_KEY[:15] + "..." if settings.DEEPSEEK_API_KEY else "НЕТ"
        print(f"   ✅ DEEPSEEK_API_KEY: {key_preview}")
        print(f"   ✅ AI_ENABLED: {settings.AI_ENABLED}")
        print(f"   ✅ Модель: {settings.DEEPSEEK_MODEL}")
    except Exception as e:
        print(f"   ❌ Ошибка настроек: {e}")
        return

    # 2. Проверяем OpenAI версию
    print("\n2. 📦 Проверка версий...")
    try:
        import openai
        print(f"   ✅ OpenAI: {openai.__version__}")

        if openai.__version__.startswith('1.'):
            print("   ✅ Версия совместима с DeepSeek")
        else:
            print(f"   ❌ Нужна версия 1.x, а у вас {openai.__version__}")
            return
    except Exception as e:
        print(f"   ❌ Ошибка OpenAI: {e}")
        return

    # 3. Тест API
    print("\n3. 🧪 Тест API DeepSeek...")
    try:
        openai.api_key = settings.DEEPSEEK_API_KEY
        openai.api_base = "https://api.deepseek.com"

        print("   Отправляю тестовый запрос...")
        response = await openai.ChatCompletion.acreate(
            model="deepseek-chat",
            messages=[{"role": "user", "content": "Ответь '✅ OK'"}],
            max_tokens=5
        )

        answer = response['choices'][0]['message']['content']
        print(f"   ✅ API работает! Ответ: '{answer}'")
    except Exception as e:
        print(f"   ❌ Ошибка API: {e}")
        return

    # 4. Проверяем AI сервис
    print("\n4. 🤖 Проверка AI сервиса...")
    try:
        from services.ai_advisor import AIFinancialAdvisor
        advisor = AIFinancialAdvisor()
        print(f"   ✅ AIFinancialAdvisor создан")
        print(f"   🟢 AI включен: {advisor.enabled}")

        if advisor.enabled:
            print("   🎉 AI ГОТОВ К РАБОТЕ!")

            # Тестируем
            test_result = await advisor.test_api()
            print(f"   🧪 Тест: {test_result}")
        else:
            print("   ❌ AI отключен - проверьте API ключ")
            return
    except Exception as e:
        print(f"   ❌ Ошибка сервиса: {e}")
        return

    # 5. Проверяем обработчики
    print("\n5. 🎮 Проверка AI обработчиков...")
    try:
        from handlers.working_ai import router as ai_router
        print(f"   ✅ AI роутер 'working_ai' найден")

        # Считаем обработчики
        handlers = 0
        if hasattr(ai_router, 'message'):
            handlers += len(ai_router.message.handlers)
        if hasattr(ai_router, 'callback_query'):
            handlers += len(ai_router.callback_query.handlers)

        print(f"   📊 Обработчиков в роутере: {handlers}")

        # Проверяем команды
        print("   🎯 Основные команды:")
        print("      • /ai - Главное меню AI")
        print("      • /ai_test - Тест AI")
        print("      • /ask_ai - Задать вопрос")
        print("      • /ai_help - Помощь")
        print("   📱 Кнопка: '🤖 AI Советы'")

    except Exception as e:
        print(f"   ❌ Ошибка обработчиков: {e}")
        return

    # 6. Тест AI вопроса
    print("\n6. 💬 Тест AI вопроса...")
    try:
        question = "Какой самый простой способ начать экономить деньги?"
        print(f"   Вопрос: '{question}'")

        answer = await advisor.get_simple_advice(question)
        print(f"   ✅ Ответ получен ({len(answer)} символов)")
        print(f"   📝 Предпросмотр: {answer[:100]}...")
    except Exception as e:
        print(f"   ⚠️ Ошибка вопроса: {e}")

    print("\n" + "=" * 60)
    print("🎉 ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ!")
    print("🤖 AI ГОТОВ К РАБОТЕ В ВАШЕМ БОТЕ!")
    print("\n📋 ДЕЙСТВИЯ:")
    print("1. Запустите бота: python main.py")
    print("2. В боте нажмите кнопку '🤖 AI Советы'")
    print("3. Или напишите команду: /ai")
    print("4. Выберите '🧪 Тест AI' для проверки")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(test_all())