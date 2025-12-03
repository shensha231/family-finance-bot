from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder
from typing import List, Dict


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


def get_family_management_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура управления семьей"""
    builder = InlineKeyboardBuilder()

    actions = [
        ("👥 Участники", "family_members"),
        ("📊 Бюджет", "family_budget"),
        ("🎯 Цели семьи", "family_goals"),
        ("⚙️ Настройки", "family_settings"),
        ("➕ Пригласить", "family_invite"),
        ("🚪 Выйти", "family_leave")
    ]

    for text, data in actions:
        builder.add(InlineKeyboardButton(text=text, callback_data=data))

    builder.adjust(2, 2, 2)
    return builder.as_markup()


def get_family_members_keyboard(members: List[Dict]) -> InlineKeyboardMarkup:
    """Клавиатура участников семьи"""
    builder = InlineKeyboardBuilder()

    for member in members:
        role_emoji = {
            "owner": "👑",
            "admin": "⚡",
            "member": "👤"
        }.get(member.get('role', 'member'), "👤")

        builder.add(InlineKeyboardButton(
            text=f"{role_emoji} {member.get('first_name', 'Неизвестно')}",
            callback_data=f"member_{member.get('user_id', 0)}"
        ))

    builder.add(InlineKeyboardButton(
        text="➕ Добавить участника",
        callback_data="add_member"
    ))

    builder.add(InlineKeyboardButton(
        text="🔙 Назад",
        callback_data="family_back"
    ))

    builder.adjust(1)
    return builder.as_markup()