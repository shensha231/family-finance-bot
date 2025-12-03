# handlers/settings_handlers.py
from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
import logging

from keyboards import (
    get_main_menu_keyboard,
    get_settings_menu_keyboard
)

logger = logging.getLogger(__name__)
router = Router()

# ========== НАВИГАЦИЯ ==========

@router.message(F.text == "⚙️ Настройки")
async def show_settings_menu(message: Message, state: FSMContext):
    """Показать меню настроек"""
    await state.clear()
    await message.answer(
        "⚙️ *Настройки приложения*\n\n"
        "Настройте бота под себя:",
        reply_markup=get_settings_menu_keyboard(),
        parse_mode="Markdown"
    )

# ========== ФУНКЦИОНАЛЬНЫЕ КНОПКИ НАСТРОЕК ==========

@router.message(F.text == "💰 Валюта")
async def change_currency(message: Message):
    """Изменить валюту"""
    await message.answer(
        "💰 *Настройка валюты*\n\n"
        "Текущая валюта: RUB (Российский рубль)\n\n"
        "Доступные валюты:\n"
        "1. RUB - Российский рубль\n"
        "2. USD - Доллар США\n"
        "3. EUR - Евро\n"
        "4. KZT - Казахстанский тенге\n"
        "5. BYN - Белорусский рубль\n\n"
        "Для смены валюты:\n"
        "`/set_currency USD`\n\n"
        "💡 Курсы обновляются автоматически",
        reply_markup=get_settings_menu_keyboard(),
        parse_mode="Markdown"
    )

@router.message(F.text == "🔔 Уведомления")
async def manage_notifications(message: Message):
    """Управление уведомлениями"""
    await message.answer(
        "🔔 *Настройка уведомлений*\n\n"
        "📱 Текущие настройки:\n"
        "✅ Ежедневный отчет: 20:00\n"
        "✅ Уведомления о больших расходах\n"
        "❌ Напоминания о целях\n"
        "✅ Советы от AI\n\n"
        "⚙️ Команды для настройки:\n"
        "• `/notify daily off` - выкл. ежедневные\n"
        "• `/notify goals on` - вкл. цели\n"
        "• `/notify time 21:00` - изменить время\n\n"
        "🔕 Отправьте 'Выключить все' для отключения",
        reply_markup=get_settings_menu_keyboard(),
        parse_mode="Markdown"
    )

@router.message(F.text == "🎨 Тема")
async def change_theme(message: Message):
    """Изменить тему"""
    await message.answer(
        "🎨 *Настройка темы интерфейса*\n\n"
        "Текущая тема: Светлая 🌞\n\n"
        "Доступные темы:\n"
        "1. Светлая 🌞 - стандартная\n"
        "2. Темная 🌙 - для ночи\n"
        "3. Контрастная ⚫⚪\n"
        "4. Финансовая 💰\n\n"
        "Для смены темы:\n"
        "`/set_theme dark`\n\n"
        "💡 Тема применяется ко всем меню",
        reply_markup=get_settings_menu_keyboard(),
        parse_mode="Markdown"
    )

@router.message(F.text == "📊 Лимиты")
async def manage_limits(message: Message):
    """Управление лимитами"""
    await message.answer(
        "📊 *Настройка финансовых лимитов*\n\n"
        "🎯 Текущие лимиты:\n"
        "• Продукты: 25,000 руб./мес\n"
        "• Развлечения: 15,000 руб./мес\n"
        "• Транспорт: 12,000 руб./мес\n\n"
        "⚠️ Превышения за январь:\n"
        "• Развлечения: +3,000 руб.\n\n"
        "⚙️ Команды:\n"
        "• `/set_limit продукты 20000`\n"
        "• `/limits` - все лимиты\n"
        "• `/reset_limits` - сбросить\n\n"
        "💡 Лимиты помогают контролировать расходы",
        reply_markup=get_settings_menu_keyboard(),
        parse_mode="Markdown"
    )

@router.message(F.text == "🗑️ Очистить данные")
async def clear_data(message: Message):
    """Очистить данные"""
    await message.answer(
        "🗑️ *Очистка данных*\n\n"
        "⚠️ *Внимание! Это действие необратимо.*\n\n"
        "Что можно очистить:\n"
        "1. Историю транзакций\n"
        "2. Все настройки\n"
        "3. Категории\n"
        "4. Цели\n"
        "5. Все данные (полный сброс)\n\n"
        "🛡️ Для подтверждения:\n"
        "`/clear confirmed transactions`\n\n"
        "💡 Рекомендуется сделать экспорт перед очисткой",
        reply_markup=get_settings_menu_keyboard(),
        parse_mode="Markdown"
    )

# ========== КНОПКА НАЗАД ==========

@router.message(F.text == "⬅️ Назад")
async def back_to_main_from_settings(message: Message, state: FSMContext):
    """Вернуться в главное меню"""
    await state.clear()
    await message.answer(
        "🏠 *Главное меню*\n\n"
        "Выберите раздел:",
        reply_markup=get_main_menu_keyboard(),
        parse_mode="Markdown"
    )