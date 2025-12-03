# handlers/goals_handlers.py
from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
import logging

from keyboards import (
    get_main_menu_keyboard,
    get_goals_menu_keyboard
)

logger = logging.getLogger(__name__)
router = Router()

# ========== НАВИГАЦИЯ ==========

@router.message(F.text == "🎯 Цели")
async def show_goals_menu(message: Message, state: FSMContext):
    """Показать меню целей"""
    await state.clear()
    await message.answer(
        "🎯 *Финансовые цели*\n\n"
        "Ставьте цели и отслеживайте прогресс:",
        reply_markup=get_goals_menu_keyboard(),
        parse_mode="Markdown"
    )

# ========== ФУНКЦИОНАЛЬНЫЕ КНОПКИ ЦЕЛЕЙ ==========

@router.message(F.text == "🎯 Новая цель")
async def create_new_goal(message: Message):
    """Создать новую цель"""
    await message.answer(
        "🎯 *Создание новой цели*\n\n"
        "📝 Примеры целей:\n"
        "• Накопить на отпуск: 150,000 руб.\n"
        "• Купить машину: 1,500,000 руб.\n"
        "• Ремонт квартиры: 500,000 руб.\n\n"
        "Для создания цели:\n"
        "`/new_goal Отпуск 150000 2024-06-30`\n\n"
        "Или заполните по шагам:",
        reply_markup=ReplyKeyboardRemove(),
        parse_mode="Markdown"
    )
    # TODO: Добавить FSM для создания цели

@router.message(F.text == "💳 Внести средства")
async def add_funds_to_goal(message: Message):
    """Внести средства в цель"""
    await message.answer(
        "💳 *Внесение средств в цель*\n\n"
        "📋 Ваши цели:\n"
        "1. Отпуск (50,000/150,000 руб.)\n"
        "2. Новый телефон (15,000/30,000 руб.)\n\n"
        "Для внесения средств:\n"
        "`/add_to_goal 1 10000` - добавить 10,000 руб. к цели 1\n\n"
        "Выберите цель для пополнения:",
        reply_markup=get_goals_menu_keyboard(),
        parse_mode="Markdown"
    )

@router.message(F.text == "📋 Мои цели")
async def show_my_goals(message: Message):
    """Показать мои цели"""
    await message.answer(
        "📋 *Мои финансовые цели*\n\n"
        "🎯 Активные цели:\n"
        "1. *Отпуск на Мальдивах*\n"
        "   Цель: 150,000 руб.\n"
        "   Накоплено: 50,000 руб. (33%)\n"
        "   Срок: до 30.06.2024\n\n"
        "2. *Новый iPhone*\n"
        "   Цель: 120,000 руб.\n"
        "   Накоплено: 45,000 руб. (38%)\n"
        "   Срок: до 15.03.2024\n\n"
        "💡 Прогресс по всем целям: 35%",
        reply_markup=get_goals_menu_keyboard(),
        parse_mode="Markdown"
    )

@router.message(F.text == "🏆 Достижения")
async def show_achievements(message: Message):
    """Показать достижения"""
    await message.answer(
        "🏆 *Достижения*\n\n"
        "✅ Завершенные цели:\n"
        "• Ноутбук - 80,000 руб. (выполнено 15.01.2024)\n"
        "• Курсы - 40,000 руб. (выполнено 10.12.2023)\n\n"
        "🎖️ Награды:\n"
        "• Первая цель - 🥇\n"
        "• 100,000 руб. накоплений - 🏅\n"
        "• Месяц без лишних расходов - ⭐\n\n"
        "📈 Статистика:\n"
        "• Всего завершено: 5 целей\n"
        "• Общая сумма: 350,000 руб.\n"
        "• Среднее время достижения: 3.5 месяца",
        reply_markup=get_goals_menu_keyboard(),
        parse_mode="Markdown"
    )

# ========== КНОПКА НАЗАД ==========

@router.message(F.text == "⬅️ Назад")
async def back_to_main_from_goals(message: Message, state: FSMContext):
    """Вернуться в главное меню"""
    await state.clear()
    await message.answer(
        "🏠 *Главное меню*\n\n"
        "Выберите раздел:",
        reply_markup=get_main_menu_keyboard(),
        parse_mode="Markdown"
    )