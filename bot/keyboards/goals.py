from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder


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


def get_goal_actions_keyboard(goal_id: int) -> InlineKeyboardMarkup:
    """Клавиатура действий с целью"""
    builder = InlineKeyboardBuilder()

    actions = [
        ("💰 Внести", f"goal_add_{goal_id}"),
        ("✏️ Редактировать", f"goal_edit_{goal_id}"),
        ("📊 Прогресс", f"goal_progress_{goal_id}"),
        ("🗑️ Удалить", f"goal_delete_{goal_id}")
    ]

    for text, data in actions:
        builder.add(InlineKeyboardButton(text=text, callback_data=data))

    builder.adjust(2, 2)
    return builder.as_markup()