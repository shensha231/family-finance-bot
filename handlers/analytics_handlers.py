# handlers/analytics_handlers.py
from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
import logging

from keyboards import (
    get_main_menu_keyboard,
    get_analytics_menu_keyboard
)

logger = logging.getLogger(__name__)
router = Router()

# ========== НАВИГАЦИЯ ==========

@router.message(F.text == "📊 Аналитика")
async def show_analytics_menu(message: Message, state: FSMContext):
    """Показать меню аналитики"""
    await state.clear()
    await message.answer(
        "📊 *Аналитика и отчеты*\n\n"
        "Анализируйте ваши финансы:",
        reply_markup=get_analytics_menu_keyboard(),
        parse_mode="Markdown"
    )

# ========== ФУНКЦИОНАЛЬНЫЕ КНОПКИ АНАЛИТИКИ ==========

@router.message(F.text == "📅 Отчет за месяц")
async def monthly_report(message: Message):
    """Показать отчет за месяц"""
    await message.answer(
        "📅 *Отчет за месяц*\n\n"
        "📊 Январь 2024:\n"
        "• Доходы: 150,000 руб. (+15%)\n"
        "• Расходы: 85,000 руб. (-5%)\n"
        "• Накопления: 65,000 руб.\n\n"
        "🏆 Категории расходов:\n"
        "1. Продукты - 25,000 руб. (29%)\n"
        "2. Транспорт - 15,000 руб. (18%)\n"
        "3. Развлечения - 12,000 руб. (14%)\n"
        "4. ЖКХ - 10,000 руб. (12%)\n"
        "5. Одежда - 8,000 руб. (9%)\n\n"
        "📈 Тенденция: расходы снизились на 5%",
        reply_markup=get_analytics_menu_keyboard(),
        parse_mode="Markdown"
    )

@router.message(F.text == "📈 Статистика")
async def show_statistics(message: Message):
    """Показать статистику"""
    await message.answer(
        "📈 *Статистика*\n\n"
        "📊 Общая статистика:\n"
        "• Всего транзакций: 156\n"
        "• Средний доход: 120,000 руб./мес\n"
        "• Средний расход: 75,000 руб./мес\n"
        "• Коэффициент накопления: 37%\n\n"
        "🎯 Показатели:\n"
        "• Финансовая подушка: 450,000 руб.\n"
        "• Долги: 0 руб. ✅\n"
        "• Инвестиции: 200,000 руб.\n\n"
        "📱 Используйте `/stats` для детальной статистики",
        reply_markup=get_analytics_menu_keyboard(),
        parse_mode="Markdown"
    )

@router.message(F.text == "📊 Графики")
async def show_charts(message: Message):
    """Показать графики"""
    await message.answer(
        "📊 *Графики и диаграммы*\n\n"
        "📉 Доступные графики:\n"
        "1. Динамика доходов/расходов\n"
        "2. Структура расходов (круговая)\n"
        "3. Накопления по месяцам\n"
        "4. Сравнение с прошлым годом\n\n"
        "📱 Команды:\n"
        "• `/chart expenses` - график расходов\n"
        "• `/chart income` - график доходов\n"
        "• `/chart pie` - круговая диаграмма\n\n"
        "⚙️ Настройки отображения в разработке",
        reply_markup=get_analytics_menu_keyboard(),
        parse_mode="Markdown"
    )

@router.message(F.text == "🔮 Прогноз")
async def show_forecast(message: Message):
    """Показать прогноз"""
    await message.answer(
        "🔮 *Финансовый прогноз*\n\n"
        "📈 На основе ваших данных:\n"
        "• Через 3 месяца: +195,000 руб.\n"
        "• Через 6 месяцев: +390,000 руб.\n"
        "• Через 1 год: +780,000 руб.\n\n"
        "🎯 При текущем темпе:\n"
        "• Цель 'Отпуск' будет достигнута через 2 месяца\n"
        "• Цель 'Машина' через 15 месяцев\n\n"
        "💡 Рекомендации:\n"
        "• Увеличьте накопления на 10%\n"
        "• Сократите развлечения на 5,000 руб.\n"
        "• Рассмотрите инвестиции",
        reply_markup=get_analytics_menu_keyboard(),
        parse_mode="Markdown"
    )

@router.message(F.text == "📤 Экспорт")
async def export_data(message: Message):
    """Экспорт данных"""
    await message.answer(
        "📤 *Экспорт данных*\n\n"
        "Доступные форматы:\n"
        "1. Excel (.xlsx) - полный отчет\n"
        "2. CSV - для анализа\n"
        "3. PDF - для печати\n"
        "4. JSON - для разработчиков\n\n"
        "📱 Команды:\n"
        "• `/export excel` - экспорт в Excel\n"
        "• `/export csv` - экспорт в CSV\n"
        "• `/export all` - все форматы\n\n"
        "⚙️ Выберите формат экспорта:",
        reply_markup=get_analytics_menu_keyboard(),
        parse_mode="Markdown"
    )

# ========== КНОПКА НАЗАД ==========

@router.message(F.text == "⬅️ Назад")
async def back_to_main_from_analytics(message: Message, state: FSMContext):
    """Вернуться в главное меню"""
    await state.clear()
    await message.answer(
        "🏠 *Главное меню*\n\n"
        "Выберите раздел:",
        reply_markup=get_main_menu_keyboard(),
        parse_mode="Markdown"
    )