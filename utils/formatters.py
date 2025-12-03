"""
Форматирование данных для отображения
"""
from datetime import datetime
from typing import Dict, Any
from config.constants import CURRENCY_SYMBOLS


def format_amount(amount: float, currency: str = "RUB") -> str:
    """
    Форматирование суммы с валютой
    """
    symbol = CURRENCY_SYMBOLS.get(currency, "₽")

    # Округляем до 2 знаков после запятой
    amount_rounded = round(amount, 2)

    # Форматируем с разделителями тысяч
    if amount_rounded.is_integer():
        formatted = f"{int(amount_rounded):,}"
    else:
        formatted = f"{amount_rounded:,.2f}"

    return f"{formatted} {symbol}".replace(",", " ").replace(".", ",")


def format_date(date: datetime, include_time: bool = False) -> str:
    """
    Форматирование даты
    """
    if include_time:
        return date.strftime("%d.%m.%Y %H:%M")
    else:
        return date.strftime("%d.%m.%Y")


def format_percentage(value: float) -> str:
    """
    Форматирование процентов
    """
    return f"{value:.1f}%"


def format_transaction_summary(summary: Dict[str, Any]) -> str:
    """
    Форматирование сводки по транзакциям
    """
    text = f"""
📊 *Сводка за {summary['period']}:*

💵 *Доходы:* {format_amount(summary['total_income'])}
💸 *Расходы:* {format_amount(summary['total_expense'])}
💰 *Баланс:* {format_amount(summary['balance'])}
📈 *Норма сбережений:* {format_percentage(summary['savings_rate'])}

📋 *Всего операций:* {summary['transaction_count']}
"""

    if summary['categories']:
        text += "\n📂 *Расходы по категориям:*\n"
        for cat in summary['categories'][:5]:  # Показываем топ-5
            text += f"• {cat['emoji']} {cat['name']}: {format_amount(cat['total'])} ({cat['percentage']:.1f}%)\n"

    return text


def format_goal_progress(goal: Dict[str, Any]) -> str:
    """
    Форматирование прогресса цели
    """
    progress = (goal['current_amount'] / goal['target_amount'] * 100) if goal['target_amount'] > 0 else 0
    remaining = goal['target_amount'] - goal['current_amount']

    # Прогресс-бар
    bar_length = 10
    filled = int(progress / 100 * bar_length)
    progress_bar = "█" * filled + "░" * (bar_length - filled)

    text = f"""
🎯 *Цель:* {goal['name']}
💰 *Целевая сумма:* {format_amount(goal['target_amount'], goal.get('currency', 'RUB'))}
📊 *Текущий прогресс:* {format_amount(goal['current_amount'], goal.get('currency', 'RUB'))}
{progress_bar} {progress:.1f}%

📅 *Осталось собрать:* {format_amount(remaining, goal.get('currency', 'RUB'))}
"""

    if goal.get('deadline'):
        deadline = goal['deadline']
        days_left = (deadline - datetime.now()).days
        text += f"⏰ *Дней осталось:* {days_left}\n"
        if days_left > 0 and remaining > 0:
            daily_need = remaining / days_left
            text += f"📈 *Нужно откладывать в день:* {format_amount(daily_need, goal.get('currency', 'RUB'))}"

    return text