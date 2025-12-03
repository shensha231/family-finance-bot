# bot/core/handlers.py
from aiogram import Router, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from bot.keyboards.main import get_main_keyboard, get_transactions_keyboard
from database.db import Database
from services.ai_service import DeepSeekAIService

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, db: Database):
    """Обработчик команды /start"""
    user = await db.get_or_create_user(
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name,
        language_code=message.from_user.language_code
    )

    welcome_text = f"""
👋 *Привет, {message.from_user.first_name}!*

Я — твой личный помощник по управлению *семейным бюджетом*! 

📊 *Что я умею:*
• 💰 Учет доходов и расходов
• 👨‍👩‍👧‍👦 Совместный семейный бюджет
• 🎯 Финансовые цели и накопления
• 📈 Аналитика и отчеты
• 🤖 AI-советы по оптимизации бюджета

🎯 *Начните с добавления первой транзакции!*

*Доступные команды:*
/help — Показать справку
/stats — Статистика
/report — Отчеты
/ai — AI помощник 🤖
"""

    await message.answer(welcome_text, reply_markup=get_main_keyboard())


@router.message(Command("help"))
async def cmd_help(message: Message):
    """Обработчик команды /help"""
    help_text = """
📖 *Справка по командам:*

*Основные команды:*
/start — Начать работу с ботом
/help — Показать эту справку
/cancel — Отменить текущее действие
/ai — AI финансовый помощник 🤖

*Управление финансами:*
/add_income — Добавить доход
/add_expense — Добавить расход
/transactions — История операций
/categories — Управление категориями

*Семейный бюджет:*
/family — Управление семьей
/family_create — Создать семью
/family_join — Присоединиться к семье
/budget — Бюджет семьи

*Цели и накопления:*
/goals — Мои цели
/goal_new — Новая цель
/savings — Накопления

*Аналитика и отчеты:*
/stats — Статистика
/report — Отчеты
/analysis — Анализ расходов
/forecast — Прогноз

*AI помощник:*
/ai — AI советы 🤖
/ai_question — Задать вопрос AI
/advice — Базовые советы (без AI)

*Для навигации используйте кнопки меню ниже 👇*
"""
    await message.answer(help_text)


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext):
    """Обработчик команды /cancel"""
    await state.clear()
    await message.answer("❌ Действие отменено.", reply_markup=get_main_keyboard())


@router.message(F.text == "🔙 Назад")
async def cmd_back(message: Message, state: FSMContext):
    """Обработчик кнопки Назад"""
    await state.clear()
    await message.answer("↩️ Возвращаемся в главное меню", reply_markup=get_main_keyboard())


@router.message(F.text == "💰 Транзакции")
async def cmd_transactions_menu(message: Message):
    """Меню транзакций"""
    await message.answer("💼 *Управление транзакциями*", reply_markup=get_transactions_keyboard())


@router.message(F.text == "👨‍👩‍👧‍👦 Семья")
async def cmd_family_menu(message: Message):
    """Меню семьи"""
    from bot.keyboards.family import get_family_keyboard
    await message.answer("👨‍👩‍👧‍👦 *Семейный бюджет*", reply_markup=get_family_keyboard())


@router.message(F.text == "🎯 Цели")
async def cmd_goals_menu(message: Message):
    """Меню целей"""
    from bot.keyboards.goals import get_goals_keyboard
    await message.answer("🎯 *Финансовые цели*", reply_markup=get_goals_keyboard())


@router.message(F.text == "📊 Аналитика")
async def cmd_analysis_menu(message: Message):
    """Меню аналитики"""
    from bot.keyboards.analysis import get_analysis_keyboard
    await message.answer("📊 *Аналитика и отчеты*", reply_markup=get_analysis_keyboard())


@router.message(F.text == "🤖 AI Советы")
async def cmd_ai_menu(message: Message):
    """Меню AI советов - теперь используем новый обработчик"""
    from handlers.ai_advice_handlers import show_ai_menu
    await show_ai_menu(message)


@router.message(Command("stats"))
async def cmd_stats(message: Message, db: Database, user: dict):
    """Статистика пользователя"""
    summary = await db.get_transaction_summary(user.id, "month")

    stats_text = f"""
📊 *Статистика за месяц:*

💵 *Доходы:* {summary['total_income']:,.2f} ₽
💸 *Расходы:* {summary['total_expense']:,.2f} ₽
💰 *Баланс:* {summary['balance']:,.2f} ₽
📈 *Норма сбережений:* {summary['savings_rate']:.1f}%

📋 *Всего операций:* {summary['transaction_count']}

🎯 *Рекомендация:* {'Отлично! Продолжайте в том же духе! ✅' if summary['savings_rate'] > 20 else 'Старайтесь откладывать 20% от дохода 💰'}
"""
    await message.answer(stats_text)


@router.message(Command("ai"))
async def cmd_ai_advice(message: Message):
    """Команда AI - перенаправляем в новый обработчик"""
    from handlers.ai_advice_handlers import show_ai_menu
    await show_ai_menu(message)


@router.message(Command("test"))
async def cmd_test(message: Message):
    """Тестовая команда"""
    await message.answer("✅ Бот работает! Все системы в норме.")