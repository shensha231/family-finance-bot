# services/ai_advisor.py
import logging
import asyncio
from typing import Dict, List, Optional, Any
import openai

from config.settings import settings

logger = logging.getLogger(__name__)


class AIFinancialAdvisor:
    """Умный финансовый советчик с DeepSeek"""

    def __init__(self):
        self.enabled = settings.AI_ENABLED

        if not self.enabled:
            logger.warning("AI Advisor: отключен (нет API ключа)")
            return

        try:
            # Настраиваем OpenAI для работы с DeepSeek (версия 1.12.0)
            openai.api_key = settings.DEEPSEEK_API_KEY
            openai.api_base = settings.DEEPSEEK_BASE_URL

            logger.info(f"✅ AI Advisor: инициализирован (модель: {settings.DEEPSEEK_MODEL})")
            logger.info(f"✅ API ключ: {settings.DEEPSEEK_API_KEY[:15]}...")
        except Exception as e:
            logger.error(f"❌ AI Advisor: ошибка инициализации - {e}")
            self.enabled = False

    async def get_simple_advice(self, question: str) -> str:
        """Получить простой совет от AI"""
        if not self.enabled:
            return "🤖 AI помощник отключен. Добавьте DeepSeek API ключ в настройки."

        try:
            logger.info(f"🤖 AI запрос: {question[:50]}...")

            # Простой запрос к AI
            response = await openai.ChatCompletion.acreate(
                model=settings.DEEPSEEK_MODEL,
                messages=[
                    {"role": "system",
                     "content": "Ты финансовый консультант для жителей России. Отвечай кратко и по делу."},
                    {"role": "user", "content": question}
                ],
                max_tokens=500,
                temperature=0.7
            )

            answer = response['choices'][0]['message']['content']
            logger.info(f"✅ AI ответ получен: {len(answer)} символов")
            return answer

        except openai.error.AuthenticationError:
            logger.error("❌ AI: Ошибка аутентификации API")
            return "❌ Ошибка API ключа. Проверьте DEEPSEEK_API_KEY в .env"
        except Exception as e:
            logger.error(f"❌ AI ошибка: {e}")
            return f"❌ Не удалось получить ответ от AI: {str(e)[:100]}"

    async def test_api(self) -> str:
        """Тест API"""
        if not self.enabled:
            return "❌ AI отключен"

        try:
            response = await openai.ChatCompletion.acreate(
                model=settings.DEEPSEEK_MODEL,
                messages=[
                    {"role": "user", "content": "Ответь просто '✅ AI работает' если все в порядке"}
                ],
                max_tokens=10
            )

            answer = response['choices'][0]['message']['content']
            return f"✅ API работает! Ответ: '{answer}'"

        except Exception as e:
            return f"❌ Ошибка API: {str(e)[:100]}"


# Создаем глобальный экземпляр
ai_advisor = AIFinancialAdvisor()


# Простая функция для проверки
async def test_ai_connection():
    """Тест соединения с AI"""
    advisor = AIFinancialAdvisor()
    if not advisor.enabled:
        return "❌ AI отключен"

    try:
        result = await advisor.test_api()
        return result
    except Exception as e:
        return f"❌ Ошибка: {e}"