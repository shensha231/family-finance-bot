# handlers/simple_ai.py
import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.filters import Command

from services.ai_advisor import ai_advisor

logger = logging.getLogger(__name__)
router = Router()


@router.message(Command("ai"))
async def cmd_ai(message: Message):
    """Команда AI"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🧪 Тест AI", callback_data="ai_test"),
            InlineKeyboardButton(text="💡 Совет", callback_data="ai_tip")
        ],
        [
            InlineKeyboardButton(text="❓ Вопрос", callback_data="ai_ask"),
            InlineKeyboardButton(text="ℹ️ Статус", callback_data="ai_status")
        ]
    ])

    status = "✅ Включен" if ai_advisor.enabled else "❌ Отключен"

    await message.answer(
        f"🤖 *AI Финансовый помощник*\n\n"
        f"*Статус:* {status}\n\n"
        "*Что умею:*\n"
        "• Отвечать на финансовые вопросы\n"
        "• Давать советы по экономии\n"
        "• Помогать с бюджетом\n\n"
        "Выберите действие:",
        reply_markup=keyboard
    )


@router.message(F.text == "🤖 AI Советы")
async def button_ai(message: Message):
    """Кнопка AI"""
    await cmd_ai(message)


@router.callback_query(F.data == "ai_test")
async def ai_test(callback: CallbackQuery):
    """Тест AI"""
    await callback.answer("🧪 Тестирую AI...")

    result = await ai_advisor.test_api()
    await callback.message.answer(result)


@router.callback_query(F.data == "ai_tip")
async def ai_tip(callback: CallbackQuery):
    """Совет от AI"""
    await callback.answer("💡 Ищу совет...")

    tip = await ai_advisor.get_simple_advice(
        "Дай один краткий совет по экономии денег для семьи в России"
    )
    await callback.message.answer(f"💡 *Совет от AI:*\n\n{tip}")


@router.callback_query(F.data == "ai_ask")
async def ai_ask_start(callback: CallbackQuery):
    """Начать вопрос"""
    await callback.message.answer(
        "❓ *Задайте вопрос AI*\n\n"
        "Примеры:\n"
        "• Как накопить на отпуск?\n"
        "• Как экономить на продуктах?\n"
        "• Как вести семейный бюджет?\n\n"
        "Напишите ваш вопрос:"
    )
    # Здесь можно добавить FSM для ожидания ответа


@router.message(Command("ask"))
async def cmd_ask(message: Message):
    """Быстрый вопрос"""
    if len(message.text) < 10:
        await message.answer("Напишите вопрос после команды: /ask ваш_вопрос")
        return

    question = message.text[5:].strip()
    await message.answer(f"🤔 *Ваш вопрос:* {question}\n\n⏳ AI думает...")

    answer = await ai_advisor.get_simple_advice(question)
    await message.answer(f"🤖 *Ответ AI:*\n\n{answer}")


@router.callback_query(F.data == "ai_status")
async def ai_status(callback: CallbackQuery):
    """Статус AI"""
    status = "✅ Включен" if ai_advisor.enabled else "❌ Отключен"

    await callback.answer("Статус AI")
    await callback.message.answer(
        f"🤖 *Статус AI помощника:*\n\n"
        f"• Состояние: {status}\n"
        f"• API ключ: {'✅ Настроен' if ai_advisor.enabled else '❌ Не настроен'}\n"
        f"• Модель: {settings.DEEPSEEK_MODEL}\n\n"
        f"*Команды:*\n"
        f"/ai - Открыть помощник\n"
        f"/ask вопрос - Задать вопрос\n"
        f"/test_ai - Тест API"
    )


@router.message(Command("test_ai"))
async def cmd_test_ai(message: Message):
    """Тест AI из командной строки"""
    result = await ai_advisor.test_api()
    await message.answer(result)