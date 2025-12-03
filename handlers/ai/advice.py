import logging
from aiogram import Dispatcher, types
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup

from database.db import Database
from config.settings import DATABASE_URL
from config.constants import EMOJIS
import random

logger = logging.getLogger(__name__)
db = Database(DATABASE_URL)

class AIForm(StatesGroup):
    waiting_for_question = State()

def get_ai_menu():
    """Меню AI помощника"""
    keyboard = types.InlineKeyboardMarkup(row_width=2)

    buttons = [
        types.InlineKeyboardButton(
            f"{EMOJIS.get('lightning', '💡')} Получить совет",
            callback_data="get_advice"
        ),
        types.InlineKeyboardButton(
            f"{EMOJIS.get('chart', '📊')} Проанализировать",
            callback_data="analyze_expenses"
        ),
        types.InlineKeyboardButton(
            f"{EMOJIS.get('goal', '🎯')} Помощь с целями",
            callback_data="help_goals"
        ),
        types.InlineKeyboardButton(
            f"{EMOJIS.get('money_bag', '💰')} Оптимизировать",
            callback_data="optimize_budget"
        ),
        types.InlineKeyboardButton(
            f"{EMOJIS.get('question', '❓')} Задать вопрос",
            callback_data="ask_ai_question"
        ),
        types.InlineKeyboardButton(
            f"{EMOJIS.get('back', '◀️')} Назад",
            callback_data="back_to_main"
        )
    ]

    keyboard.add(*buttons)
    return keyboard

async def show_ai_assistant(callback_query: types.CallbackQuery):
    """Показать меню AI помощника"""
    await callback_query.message.edit_text(
        f"{EMOJIS.get('ai', '🤖')} *AI Финансовый помощник*\n\n"
        f"*Статус:* ✅ Готов помочь\n\n"
        f"*Что умеет:*\n"
        f"• {EMOJIS.get('lightning', '💡')} Давать персонализированные финансовые советы\n"
        f"• {EMOJIS.get('chart', '📊')} Анализировать ваши расходы\n"
        f"• {EMOJIS.get('goal', '🎯')} Помогать с постановкой целей\n"
        f"• {EMOJIS.get('money_bag', '💰')} Оптимизировать бюджет\n"
        f"• {EMOJIS.get('chart_increasing', '📈')} Давать инвестиционные рекомендации\n\n"
        f"Выберите действие ниже 👇",
        parse_mode="Markdown",
        reply_markup=get_ai_menu()
    )
    await callback_query.answer()

async def get_ai_advice(callback_query: types.CallbackQuery):
    """Получить финансовый совет"""
    try:
        user = await db.get_or_create_user(callback_query.from_user.id)
        summary = await db.get_transaction_summary(user.id, "month")

        # Генерация персонализированного совета
        advice = generate_personal_advice(summary)

        await callback_query.message.edit_text(
            f"{EMOJIS.get('lightning', '💡')} *Персонализированный финансовый совет*\n\n"
            f"{advice}\n\n"
            f"*Ваши показатели за месяц:*\n"
            f"• Доходы: {summary.get('total_income', 0):,.2f} ₽\n"
            f"• Расходы: {summary.get('total_expense', 0):,.2f} ₽\n"
            f"• Баланс: {summary.get('balance', 0):,.2f} ₽\n"
            f"• Сбережения: {summary.get('savings_rate', 0):.1f}%\n\n"
            f"Нужен другой совет?",
            parse_mode="Markdown",
            reply_markup=get_ai_menu()
        )
        await callback_query.answer()
    except Exception as e:
        logger.error(f"Ошибка в get_ai_advice: {e}")
        await callback_query.answer("❌ Ошибка получения данных")

def generate_personal_advice(summary: dict) -> str:
    """Генерация персонализированного финансового совета"""
    balance = summary.get('balance', 0)
    savings_rate = summary.get('savings_rate', 0)
    total_income = summary.get('total_income', 0)
    total_expense = summary.get('total_expense', 0)

    advice_pool = []

    if savings_rate < 10:
        advice_pool.extend([
            "💰 *Повысьте процент сбережений до 20%*: Откладывайте минимум 20% от дохода каждый месяц.",
            "📊 *Создайте финансовую подушку*: Накопите сумму, равную 3-6 месяцам расходов.",
            "🎯 *Установите цель сбережений*: Например, 100,000 ₽ к концу года."
        ])

    if total_expense > total_income * 0.7:
        advice_pool.extend([
            "📉 *Сократите расходы*: Проанализируйте категории, где можно уменьшить траты.",
            "📱 *Отслеживайте мелкие расходы*: Часто именно они съедают бюджет.",
            "🛒 *Составляйте список покупок*: Это поможет избежать импульсных покупок."
        ])

    if balance > 0 and savings_rate > 20:
        advice_pool.extend([
            "📈 *Рассмотрите инвестиции*: Часть сбережений можно инвестировать.",
            "🏦 *Диверсифицируйте накопления*: Разделите между разными инструментами.",
            "📚 *Изучайте финансовую грамотность*: Узнайте больше об управлении деньгами."
        ])

    if len(advice_pool) == 0:
        advice_pool = [
            "✅ *Отличные финансовые привычки!* Продолжайте в том же духе.",
            "📊 *Регулярно анализируйте бюджет*: Это поможет сохранить контроль.",
            "🎯 *Ставьте новые финансовые цели*: Всегда есть куда расти."
        ]

    return random.choice(advice_pool)

async def analyze_expenses(callback_query: types.CallbackQuery):
    """Анализ расходов"""
    try:
        user = await db.get_or_create_user(callback_query.from_user.id)
        summary = await db.get_transaction_summary(user.id, "month")

        analysis_text = generate_expense_analysis(summary)

        await callback_query.message.edit_text(
            analysis_text,
            parse_mode="Markdown",
            reply_markup=get_ai_menu()
        )
        await callback_query.answer()
    except Exception as e:
        logger.error(f"Ошибка в analyze_expenses: {e}")
        await callback_query.answer("❌ Ошибка анализа данных")

def generate_expense_analysis(summary: dict) -> str:
    """Генерация анализа расходов"""
    categories = summary.get('categories', [])
    total_expense = summary.get('total_expense', 0)

    if not categories:
        return f"{EMOJIS.get('info', 'ℹ️')} *Анализ расходов*\n\nЗа выбранный период расходов не найдено."

    # Сортируем по убыванию суммы
    categories.sort(key=lambda x: x.get('total', 0), reverse=True)

    text = f"{EMOJIS.get('chart', '📊')} *Анализ расходов за месяц*\n\n"
    text += f"*Топ-5 категорий:*\n\n"

    for i, cat in enumerate(categories[:5], 1):
        percentage = cat.get('percentage', 0)
        total = cat.get('total', 0)
        emoji = cat.get('emoji', '📁')

        text += f"{i}. {emoji} *{cat['name']}*\n"
        text += f"   Сумма: {total:,.2f} ₽ ({percentage:.1f}%)\n\n"

    # Рекомендации
    if categories and len(categories) > 0:
        top_category = categories[0]
        if top_category.get('percentage', 0) > 40:
            text += f"💡 *Рекомендация:*\n"
            text += f"Категория '{top_category['name']}' составляет более 40% расходов. "
            text += f"Рассмотрите возможность сокращения трат в этой категории.\n\n"

    text += f"*Общая сумма расходов:* {total_expense:,.2f} ₽\n"
    text += f"*Количество транзакций:* {summary.get('transaction_count', 0)}\n"

    return text

async def optimize_budget(callback_query: types.CallbackQuery):
    """Оптимизация бюджета"""
    try:
        user = await db.get_or_create_user(callback_query.from_user.id)
        summary = await db.get_transaction_summary(user.id, "month")

        optimization_tips = generate_optimization_tips(summary)

        await callback_query.message.edit_text(
            f"{EMOJIS.get('money_bag', '💰')} *Оптимизация бюджета*\n\n"
            f"{optimization_tips}\n\n"
            f"*Ваши показатели:*\n"
            f"• Процент сбережений: {summary.get('savings_rate', 0):.1f}%\n"
            f"• Соотношение доход/расход: {summary.get('total_expense', 0) / (summary.get('total_income', 1) or 1) * 100:.1f}%\n\n"
            f"*Рекомендации:*\n"
            f"1. Стремитесь к 20% сбережений\n"
            f"2. Держите расходы ниже 70% от дохода\n"
            f"3. Создайте финансовую подушку",
            parse_mode="Markdown",
            reply_markup=get_ai_menu()
        )
        await callback_query.answer()
    except Exception as e:
        logger.error(f"Ошибка в optimize_budget: {e}")
        await callback_query.answer("❌ Ошибка оптимизации")

def generate_optimization_tips(summary: dict) -> str:
    """Генерация советов по оптимизации"""
    tips = []

    savings_rate = summary.get('savings_rate', 0)
    if savings_rate < 10:
        tips.append("📉 *Низкий процент сбережений*: Попробуйте сократить необязательные расходы.")

    categories = summary.get('categories', [])
    if categories:
        top_category = categories[0]
        if top_category.get('percentage', 0) > 35:
            tips.append(f"💰 *Фокус на '{top_category['name']}'*: Эта категория составляет {top_category.get('percentage', 0):.1f}% расходов.")

    if summary.get('total_expense', 0) > summary.get('total_income', 0) * 0.8:
        tips.append("⚡ *Высокий уровень расходов*: Рассмотрите возможность увеличения доходов.")

    if not tips:
        tips.append("✅ *Бюджет сбалансирован*: Продолжайте следить за расходами.")

    return "\n".join(tips)

async def ask_ai_question(callback_query: types.CallbackQuery, state: FSMContext):
    """Задать вопрос AI"""
    await callback_query.message.edit_text(
        f"{EMOJIS.get('question', '❓')} *Задайте вопрос AI-помощнику*\n\n"
        f"Напишите ваш финансовый вопрос, и я постараюсь помочь!\n\n"
        f"Примеры вопросов:\n"
        f"• Как накопить на отпуск?\n"
        f"• Как сократить расходы на питание?\n"
        f"• Куда инвестировать небольшую сумму?\n\n"
        f"*Введите ваш вопрос:*",
        parse_mode="Markdown",
        reply_markup=types.InlineKeyboardMarkup().add(
            types.InlineKeyboardButton("◀️ Отмена", callback_data="ai_menu")
        )
    )

    await AIForm.waiting_for_question.set()
    await callback_query.answer()

async def process_ai_question(message: types.Message, state: FSMContext):
    """Обработка вопроса AI"""
    question = message.text

    # Имитация ответа AI
    ai_response = generate_ai_response(question)

    await message.answer(
        f"{EMOJIS.get('ai', '🤖')} *Ответ AI-помощника*\n\n"
        f"*Ваш вопрос:* {question}\n\n"
        f"*Ответ:* {ai_response}\n\n"
        f"Есть еще вопросы?",
        parse_mode="Markdown",
        reply_markup=get_ai_menu()
    )

    await state.finish()

def generate_ai_response(question: str) -> str:
    """Генерация ответа AI (заглушка)"""
    responses = [
        "Рекомендую начинать с создания финансовой подушки безопасности.",
        "Для начала проанализируйте ваши текущие расходы по категориям.",
        "Рассмотрите возможность автоматических накоплений каждый месяц.",
        "Важно сначала погасить высокопроцентные долги, если они есть.",
        "Диверсификация - ключ к снижению инвестиционных рисков.",
        "Начните с небольшой суммы и регулярно увеличивайте инвестиции.",
        "Составьте бюджет и придерживайтесь его в течение месяца.",
        "Отслеживайте мелкие ежедневные расходы - они часто складываются в крупные суммы."
    ]

    # Простая логика на основе ключевых слов
    question_lower = question.lower()

    if "накоп" in question_lower or "копил" in question_lower:
        return "Для накоплений рекомендую: 1) определить цель, 2) установить срок, 3) автоматизировать отчисления, 4) использовать отдельный счет."
    elif "инвест" in question_lower:
        return "Для начинающих инвесторов: начните с ETF, изучите основы, инвестируйте регулярно небольшие суммы, диверсифицируйте портфель."
    elif "кредит" in question_lower or "долг" in question_lower:
        return "При работе с долгами: 1) составьте список всех долгов, 2) сначала гасите с высокими процентами, 3) договоритесь о реструктуризации."
    elif "бюджет" in question_lower or "расход" in question_lower:
        return "Для оптимизации бюджета: 1) отслеживайте все расходы, 2) выделите обязательные траты, 3) сократите необязательные, 4) пересматривайте бюджет ежемесячно."
    else:
        return random.choice(responses)

def register_advice_handlers(dp: Dispatcher):
    """Регистрация AI обработчиков"""
    # Главное меню AI
    dp.register_callback_query_handler(
        show_ai_assistant,
        lambda c: c.data == "ai_assistant"
    )

    # AI советы
    dp.register_callback_query_handler(
        get_ai_advice,
        lambda c: c.data == "get_advice"
    )

    # Анализ расходов
    dp.register_callback_query_handler(
        analyze_expenses,
        lambda c: c.data == "analyze_expenses"
    )

    # Оптимизация бюджета
    dp.register_callback_query_handler(
        optimize_budget,
        lambda c: c.data == "optimize_budget"
    )

    # Вопрос AI
    dp.register_callback_query_handler(
        ask_ai_question,
        lambda c: c.data == "ask_ai_question"
    )

    # Обработка вопроса
    dp.register_message_handler(
        process_ai_question,
        state=AIForm.waiting_for_question
    )

    # Навигация
    dp.register_callback_query_handler(
        show_ai_assistant,
        lambda c: c.data == "ai_menu"
    )