from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
import logging

logger = logging.getLogger(__name__)
router = Router()

# Обработчики для кнопок главного меню
@router.message(F.text == "💰 Транзакции")
async def transactions_menu(message: Message):
    from bot.keyboards.transactions import get_transactions_keyboard
    await message.answer(
        "💼 *Управление транзакциями*",
        reply_markup=get_transactions_keyboard()
    )

@router.message(F.text == "👨‍👩‍👧‍👦 Семья")
async def family_menu(message: Message):
    from bot.keyboards.family import get_family_keyboard
    await message.answer(
        "👨‍👩‍👧‍👦 *Семейный бюджет*",
        reply_markup=get_family_keyboard()
    )

@router.message(F.text == "🎯 Цели")
async def goals_menu(message: Message):
    from bot.keyboards.goals import get_goals_keyboard
    await message.answer(
        "🎯 *Финансовые цели*",
        reply_markup=get_goals_keyboard()
    )

@router.message(F.text == "📊 Аналитика")
async def analytics_menu(message: Message):
    from bot.keyboards.analysis import get_analysis_keyboard
    await message.answer(
        "📊 *Аналитика и отчеты*",
        reply_markup=get_analysis_keyboard()
    )

@router.message(F.text == "🤖 AI Советы")
async def ai_menu(message: Message):
    from bot.keyboards.ai import get_ai_keyboard
    await message.answer(
        "🤖 *AI Финансовый помощник*\n\n"
        "*Статус:* ✅ Готов помочь\n\n"
        "*Что умеет:*\n"
        "• 💡 Давать персонализированные финансовые советы\n"
        "• 📊 Анализировать ваши расходы\n"
        "• 🎯 Помогать с постановкой целей\n"
        "• 💰 Оптимизировать бюджет\n"
        "• 📈 Давать инвестиционные рекомендации\n\n"
        "Выберите действие ниже 👇",
        reply_markup=get_ai_keyboard()
    )

@router.message(F.text == "🔙 Назад")
async def back_to_main(message: Message):
    from bot.keyboards.main import get_main_keyboard
    await message.answer(
        "↩️ Возвращаемся в главное меню",
        reply_markup=get_main_keyboard()
    )