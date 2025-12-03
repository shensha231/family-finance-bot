from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from config.constants import DEFAULT_CATEGORIES


def get_categories_keyboard(transaction_type: str = "expense") -> InlineKeyboardMarkup:
    """Клавиатура выбора категории"""
    builder = InlineKeyboardBuilder()

    # Фильтруем категории по типу
    filtered_categories = [
        cat for cat in DEFAULT_CATEGORIES
        if cat['type'] in [transaction_type, 'both']
    ]

    for category in filtered_categories[:15]:  # Ограничиваем количество
        builder.add(InlineKeyboardButton(
            text=f"{category['emoji']} {category['name']}",
            callback_data=f"category_{transaction_type}_{category['id']}"
        ))

    builder.add(InlineKeyboardButton(
        text="✏️ Создать категорию",
        callback_data="create_category"
    ))

    builder.add(InlineKeyboardButton(
        text="❌ Отмена",
        callback_data="cancel_category"
    ))

    builder.adjust(2)
    return builder.as_markup()


def get_period_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура выбора периода"""
    builder = InlineKeyboardBuilder()

    periods = [
        ("📅 Сегодня", "today"),
        ("📆 Неделя", "week"),
        ("📊 Месяц", "month"),
        ("📈 Квартал", "quarter"),
        ("🎯 Год", "year"),
        ("⏰ Все время", "all")
    ]

    for text, data in periods:
        builder.add(InlineKeyboardButton(text=text, callback_data=f"period_{data}"))

    builder.adjust(2, 2, 2)
    return builder.as_markup()


def get_transaction_actions_keyboard(transaction_id: int) -> InlineKeyboardMarkup:
    """Клавиатура действий с транзакцией"""
    builder = InlineKeyboardBuilder()

    actions = [
        ("✏️ Редактировать", f"edit_{transaction_id}"),
        ("🗑️ Удалить", f"delete_{transaction_id}"),
        ("📋 Детали", f"details_{transaction_id}"),
        ("🔄 Повторить", f"repeat_{transaction_id}")
    ]

    for text, data in actions:
        builder.add(InlineKeyboardButton(text=text, callback_data=data))

    builder.adjust(2, 2)
    return builder.as_markup()


def get_type_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура выбора типа транзакции"""
    builder = InlineKeyboardBuilder()

    types = [
        ("💵 Доход", "income"),
        ("💸 Расход", "expense")
    ]

    for text, data in types:
        builder.add(InlineKeyboardButton(text=text, callback_data=f"type_{data}"))

    builder.adjust(2)
    return builder.as_markup()