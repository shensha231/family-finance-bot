#!/usr/bin/env python3
"""
Тестовый скрипт для проверки работы бота
"""
import asyncio
import os
import sys
from dotenv import load_dotenv

load_dotenv()


async def test_config():
    """Проверка конфигурации"""
    print("🔍 Проверка конфигурации...")

    # Проверяем токен бота
    bot_token = os.getenv("BOT_TOKEN")
    if not bot_token or bot_token == "your_telegram_bot_token_here":
        print("❌ Токен бота не настроен в .env файле")
        print("👉 Добавьте: BOT_TOKEN=ваш_токен")
        return False

    print(f"✅ Токен бота: {bot_token[:15]}...")

    # Проверяем DeepSeek токен
    deepseek_token = os.getenv("DEEPSEEK_API_KEY")
    if deepseek_token and deepseek_token.startswith("sk-"):
        print(f"✅ DeepSeek токен: {deepseek_token[:15]}...")
    else:
        print("⚠️ DeepSeek токен не настроен, AI функционал будет ограничен")

    # Проверяем зависимости
    try:
        import aiogram
        import aiohttp
        import sqlalchemy
        print("✅ Все зависимости установлены")
    except ImportError as e:
        print(f"❌ Отсутствует зависимость: {e}")
        print("👉 Установите: pip install -r requirements.txt")
        return False

    return True


async def test_database():
    """Проверка базы данных"""
    print("\n🗄️ Проверка базы данных...")
    try:
        from database.db import Database
        from config.settings import settings

        db = Database(settings.DATABASE_URL)
        await db.init_db()
        print("✅ База данных работает")
        await db.close()
        return True
    except Exception as e:
        print(f"❌ Ошибка базы данных: {e}")
        return False


async def test_ai_service():
    """Проверка AI сервиса"""
    print("\n🤖 Проверка AI сервиса...")
    try:
        from services.ai_service import DeepSeekAIService
        from config.settings import settings

        ai_service = DeepSeekAIService()
        if ai_service.enabled:
            print("✅ DeepSeek API настроен")

            # Тестовый запрос
            test_response = await ai_service.answer_financial_question(
                "Как начать копить деньги?"
            )
            if test_response and len(test_response) > 10:
                print("✅ AI сервис отвечает")
                print(f"📝 Пример ответа: {test_response[:100]}...")
            else:
                print("⚠️ AI сервис не отвечает")
        else:
            print("⚠️ DeepSeek API не настроен")

        return True
    except Exception as e:
        print(f"❌ Ошибка AI сервиса: {e}")
        return False


async def main():
    """Основная тестовая функция"""
    print("🧪 Тестирование Family Finance Bot\n")
    print("=" * 50)

    tests = [
        test_config,
        test_database,
        test_ai_service
    ]

    results = []
    for test in tests:
        try:
            result = await test()
            results.append(result)
        except Exception as e:
            print(f"❌ Ошибка при выполнении теста: {e}")
            results.append(False)

    print("\n" + "=" * 50)
    print("📊 Результаты тестирования:")

    for i, result in enumerate(results):
        test_name = ["Конфигурация", "База данных", "AI сервис"][i]
        status = "✅ Успешно" if result else "❌ Ошибка"
        print(f"{test_name}: {status}")

    if all(results):
        print("\n🎉 Все тесты пройдены! Бот готов к запуску.")
        print("👉 Запустите бота: python main.py")
    else:
        print("\n⚠️ Некоторые тесты не пройдены. Проверьте настройки.")

    print("\n💡 Советы:")
    print("1. Проверьте .env файл")
    print("2. Установите зависимости: pip install -r requirements.txt")
    print("3. Если AI не работает - проверьте DeepSeek токен")


if __name__ == "__main__":
    asyncio.run(main())