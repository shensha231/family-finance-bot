# keyboards/inline.py - ДОБАВЛЯЕМ НОВЫЕ КЛАВИАТУРЫ
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def get_ai_advice_keyboard():
    """Клавиатура для AI-советов"""
    buttons = [
        [
            InlineKeyboardButton(text="📊 Полный анализ", callback_data="ai_full_analysis"),
            InlineKeyboardButton(text="🛒 По категории", callback_data="ai_category_advice")
        ],
        [
            InlineKeyboardButton(text="💰 План накоплений", callback_data="ai_savings_plan"),
            InlineKeyboardButton(text="💡 Быстрый совет", callback_data="ai_quick_tips")
        ],
        [
            InlineKeyboardButton(text="◀️ Назад", callback_data="main_menu")
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_categories_keyboard():
    """Клавиатура с категориями для анализа"""
    categories = [
        "Еда", "Транспорт", "Развлечения", "Жилье",
        "Здоровье", "Одежда", "Образование", "Дети"
    ]

    buttons = []
    row = []
    for i, category in enumerate(categories):
        row.append(InlineKeyboardButton(
            text=category,
            callback_data=f"category_{category.lower()}"
        ))
        if (i + 1) % 2 == 0:
            buttons.append(row)
            row = []

    if row:
        buttons.append(row)

    buttons.append([
        InlineKeyboardButton(text="◀️ Назад", callback_data="ai_advice")
    ])

    return InlineKeyboardMarkup(inline_keyboard=buttons)