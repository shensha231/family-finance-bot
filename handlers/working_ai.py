# handlers/working_ai.py
import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.filters import Command

from services.ai_advisor import ai_advisor
from config import settings

logger = logging.getLogger(__name__)
router = Router()


@router.message(Command("ai"))
async def cmd_ai(message: Message):
    """Команда AI - ГЛАВНАЯ КОМАНДА"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🧪 Тест AI", callback_data="ai_test"),
            InlineKeyboardButton(text="💡 Совет", callback_data="ai_advice")
        ],
        [
            InlineKeyboardButton(text="💰 Финансовый совет", callback_data="ai_finance"),
            InlineKeyboardButton(text="ℹ️ Статус", callback_data="ai_status")
        ],
        [
            InlineKeyboardButton(text="❓ Задать вопрос", callback_data="ai_question_start"),
        ]
    ])

    status = "✅ Включен" if ai_advisor.enabled else "❌ Отключен"

    await message.answer(
        f"🤖 *AI Финансовый помощник*\n\n"
        f"*Статус:* {status}\n"
        f"*Модель:* {settings.DEEPSEEK_MODEL}\n\n"
        "*Что умею:*\n"
        "• 💰 Давать финансовые советы\n"
        "• 📊 Анализировать бюджет\n"
        "• 🎯 Помогать с накоплениями\n"
        "• 💡 Отвечать на вопросы\n\n"
        "*Выберите действие:*",
        reply_markup=keyboard,
        parse_mode="Markdown"
    )


@router.message(F.text == "🤖 AI Советы")
async def button_ai_advice(message: Message):
    """Кнопка AI - ГЛАВНАЯ КНОПКА"""
    await cmd_ai(message)


@router.callback_query(F.data == "ai_test")
async def ai_test_handler(callback: CallbackQuery):
    """Тест AI"""
    await callback.answer("🧪 Тестирую AI...")

    result = await ai_advisor.test_api()
    await callback.message.answer(result)


@router.callback_query(F.data == "ai_advice")
async def ai_advice_handler(callback: CallbackQuery):
    """Совет от AI"""
    await callback.answer("💡 Ищу совет...")

    question = "Дай один краткий практический совет по экономии денег для семьи в России"
    tip = await ai_advisor.get_simple_advice(question)
    await callback.message.answer(f"💡 *Совет от AI:*\n\n{tip}")


@router.callback_query(F.data == "ai_finance")
async def ai_finance_handler(callback: CallbackQuery):
    """Финансовый совет"""
    await callback.answer("💰 Анализирую финансы...")

    question = "Какие 3 главных правила ведения семейного бюджета в России?"
    advice = await ai_advisor.get_simple_advice(question)
    await callback.message.answer(f"💰 *Финансовый совет:*\n\n{advice}")


@router.callback_query(F.data == "ai_status")
async def ai_status_handler(callback: CallbackQuery):
    """Статус AI"""
    status = "✅ Включен" if ai_advisor.enabled else "❌ Отключен"
    api_key_status = "✅ Настроен" if settings.DEEPSEEK_API_KEY else "❌ Не настроен"

    await callback.answer("📊 Статус AI")
    await callback.message.answer(
        f"🤖 *Статус AI помощника:*\n\n"
        f"• Состояние: {status}\n"
        f"• API ключ: {api_key_status}\n"
        f"• Модель: {settings.DEEPSEEK_MODEL}\n"
        f"• Версия OpenAI: 1.12.0 ✅\n\n"
        f"*Команды:*\n"
        f"`/ai` - Открыть помощник\n"
        f"`/ai_test` - Тест API\n"
        f"`/ask_ai вопрос` - Задать вопрос\n"
        f"`/ai_help` - Помощь",
        parse_mode="Markdown"
    )


@router.callback_query(F.data == "ai_question_start")
async def ai_question_start(callback: CallbackQuery):
    """Начать вопрос"""
    await callback.message.answer(
        "❓ *Задайте вопрос AI помощнику*\n\n"
        "*Примеры:*\n"
        "• Как накопить на машину?\n"
        "• Как экономить на продуктах?\n"
        "• Как вести семейный бюджет?\n"
        "• Куда инвестировать деньги?\n\n"
        "Напишите ваш вопрос:"
    )


@router.message(Command("ai_test"))
async def cmd_ai_test(message: Message):
    """Тест AI из командной строки"""
    await message.answer("🧪 Тестирую соединение с AI...")
    result = await ai_advisor.test_api()
    await message.answer(result)


@router.message(Command("ask_ai"))
async def cmd_ask_ai(message: Message):
    """Быстрый вопрос AI"""
    if len(message.text) < 10:
        await message.answer("📝 Напишите вопрос после команды:\n`/ask_ai ваш_вопрос`", parse_mode="Markdown")
        return

    question = message.text[7:].strip()  # Убираем "/ask_ai "
    await message.answer(f"🤔 *Ваш вопрос:* {question}\n\n⏳ AI думает...")

    answer = await ai_advisor.get_simple_advice(question)
    await message.answer(f"🤖 *Ответ AI:*\n\n{answer}")


@router.message(Command("ai_help"))
async def cmd_ai_help(message: Message):
    """Помощь по AI"""
    help_text = """
🤖 *AI Финансовый помощник - Помощь*

*Команды:*
`/ai` - Главное меню AI
`/ai_test` - Проверить работу AI
`/ask_ai вопрос` - Задать вопрос AI
`/ai_help` - Эта справка

*Кнопки:*
"🤖 AI Советы" - в главном меню

*Примеры вопросов:*
• Как экономить на коммунальных платежах?
• Как накопить 100000₽ за полгода?
• Какой бюджет на семью из 3 человек?
• Как правильно инвестировать небольшие суммы?

*Требования:*
• API ключ DeepSeek в .env файле
• OpenAI версия 1.12.0 ✅
• Стабильное интернет-соединение
"""
    await message.answer(help_text, parse_mode="Markdown")


# Обработчик для любых сообщений с "ai" (на всякий случай)
@router.message(F.text.contains("ai"))
async def ai_catch_all(message: Message):
    """Ловим любые сообщения с AI"""
    text_lower = message.text.lower()
    if "ai" in text_lower and len(message.text) < 100:
        await message.answer(
            "🤖 Вижу вы упомянули AI!\n\n"
            "Используйте:\n"
            "• Кнопку '🤖 AI Советы'\n"
            "• Команду `/ai`\n"
            "• `/ai_help` для справки",
            parse_mode="Markdown"
        )