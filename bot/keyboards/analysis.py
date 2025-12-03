from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder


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


def get_report_types_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура типов отчетов"""
    builder = InlineKeyboardBuilder()

    report_types = [
        ("📅 Ежемесячный", "monthly"),
        ("📆 Еженедельный", "weekly"),
        ("📊 По категориям", "by_category"),
        ("📈 Тренды", "trends"),
        ("💸 Расходы", "expenses"),
        ("💵 Доходы", "incomes")
    ]

    for text, data in report_types:
        builder.add(InlineKeyboardButton(text=text, callback_data=f"report_{data}"))

    builder.adjust(2, 2, 2)
    return builder.as_markup()