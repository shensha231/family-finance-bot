from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder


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


def get_ai_actions_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура действий AI"""
    builder = InlineKeyboardBuilder()

    actions = [
        ("💡 Финансовый совет", "ai_advice"),
        ("📊 Анализ расходов", "ai_analysis"),
        ("🎯 Помощь с целями", "ai_goals"),
        ("💰 Оптимизация", "ai_optimize"),
        ("📈 Инвестиции", "ai_invest"),
        ("🏦 Кредиты", "ai_loans")
    ]

    for text, data in actions:
        builder.add(InlineKeyboardButton(text=text, callback_data=data))

    builder.adjust(2, 2, 2)
    return builder.as_markup()