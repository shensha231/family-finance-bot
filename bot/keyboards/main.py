from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder


def get_main_keyboard() -> ReplyKeyboardMarkup:
    """Главная клавиатура"""
    builder = ReplyKeyboardBuilder()

    buttons = [
        KeyboardButton(text="💰 Транзакции"),
        KeyboardButton(text="👨‍👩‍👧‍👦 Семья"),
        KeyboardButton(text="🎯 Цели"),
        KeyboardButton(text="📊 Аналитика"),
        KeyboardButton(text="🤖 AI Советы"),
        KeyboardButton(text="⚙️ Настройки")
    ]

    for button in buttons:
        builder.add(button)

    builder.adjust(2, 2, 2)
    return builder.as_markup(resize_keyboard=True)


def get_transactions_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура для транзакций"""
    builder = ReplyKeyboardBuilder()

    buttons = [
        KeyboardButton(text="💵 Добавить доход"),
        KeyboardButton(text="💸 Добавить расход"),
        KeyboardButton(text="📋 История операций"),
        KeyboardButton(text="📂 Категории"),
        KeyboardButton(text="🔄 Регулярные платежи"),
        KeyboardButton(text="🔙 Назад")
    ]

    for button in buttons:
        builder.add(button)

    builder.adjust(2, 2, 2)
    return builder.as_markup(resize_keyboard=True)


def get_family_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура для семьи"""
    builder = ReplyKeyboardBuilder()

    buttons = [
        KeyboardButton(text="👥 Участники"),
        KeyboardButton(text="📊 Общий бюджет"),
        KeyboardButton(text="👑 Права доступа"),
        KeyboardButton(text="🏠 Создать семью"),
        KeyboardButton(text="🔗 Присоединиться"),
        KeyboardButton(text="🔙 Назад")
    ]

    for button in buttons:
        builder.add(button)

    builder.adjust(2, 2, 2)
    return builder.as_markup(resize_keyboard=True)


def get_goals_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура для целей"""
    builder = ReplyKeyboardBuilder()

    buttons = [
        KeyboardButton(text="🎯 Новую цель"),
        KeyboardButton(text="📈 Мои цели"),
        KeyboardButton(text="💰 Внести средства"),
        KeyboardButton(text="🏆 Достижения"),
        KeyboardButton(text="🔙 Назад")
    ]

    for button in buttons:
        builder.add(button)

    builder.adjust(2, 2, 1)
    return builder.as_markup(resize_keyboard=True)


def get_analysis_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура для аналитики"""
    builder = ReplyKeyboardBuilder()

    buttons = [
        KeyboardButton(text="📅 Отчет за месяц"),
        KeyboardButton(text="📊 Статистика"),
        KeyboardButton(text="📈 Графики"),
        KeyboardButton(text="🔮 Прогноз"),
        KeyboardButton(text="📁 Экспорт"),
        KeyboardButton(text="🔙 Назад")
    ]

    for button in buttons:
        builder.add(button)

    builder.adjust(2, 2, 2)
    return builder.as_markup(resize_keyboard=True)


def get_ai_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура для AI"""
    builder = ReplyKeyboardBuilder()

    buttons = [
        KeyboardButton(text="💡 Получить совет"),
        KeyboardButton(text="📊 Проанализировать"),
        KeyboardButton(text="🎯 Помощь с целями"),
        KeyboardButton(text="💰 Оптимизировать"),
        KeyboardButton(text="📝 Задать вопрос"),
        KeyboardButton(text="🔙 Назад")
    ]

    for button in buttons:
        builder.add(button)

    builder.adjust(2, 2, 2)
    return builder.as_markup(resize_keyboard=True)


def get_settings_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура настроек"""
    builder = ReplyKeyboardBuilder()

    buttons = [
        KeyboardButton(text="🌍 Валюта"),
        KeyboardButton(text="🔔 Уведомления"),
        KeyboardButton(text="🎨 Тема"),
        KeyboardButton(text="📊 Лимиты"),
        KeyboardButton(text="🗑️ Очистить данные"),
        KeyboardButton(text="🔙 Назад")
    ]

    for button in buttons:
        builder.add(button)

    builder.adjust(2, 2, 2)
    return builder.as_markup(resize_keyboard=True)