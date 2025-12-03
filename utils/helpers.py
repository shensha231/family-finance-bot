"""
Вспомогательные функции
"""
import random
import string
from datetime import datetime, timedelta
from typing import List, Dict, Any


def generate_family_code(length: int = 6) -> str:
    """Генерация уникального кода для семьи"""
    characters = string.ascii_uppercase + string.digits
    return ''.join(random.choice(characters) for _ in range(length))


def calculate_savings_rate(income: float, expenses: float) -> float:
    """Расчет нормы сбережений"""
    if income <= 0:
        return 0
    return ((income - expenses) / income) * 100


def group_transactions_by_date(transactions: List[Dict]) -> Dict[str, List[Dict]]:
    """Группировка транзакций по дате"""
    grouped = {}

    for transaction in transactions:
        date_str = transaction['date'].strftime("%Y-%m-%d")
        if date_str not in grouped:
            grouped[date_str] = []
        grouped[date_str].append(transaction)

    return grouped


def calculate_average_daily_expense(transactions: List[Dict], days: int = 30) -> float:
    """Расчет средних дневных расходов"""
    if not transactions or days <= 0:
        return 0

    # Фильтруем расходы
    expenses = [t for t in transactions if t.get('transaction_type') == 'expense']

    if not expenses:
        return 0

    # Суммируем расходы
    total_expense = sum(t.get('amount', 0) for t in expenses)

    # Возвращаем среднее за день
    return total_expense / days


def get_month_name(month_number: int) -> str:
    """Получить название месяца по номеру"""
    months = [
        "Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
        "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"
    ]
    return months[month_number - 1] if 1 <= month_number <= 12 else "Неизвестный месяц"


def format_duration(days: int) -> str:
    """Форматирование длительности"""
    if days == 0:
        return "сегодня"
    elif days == 1:
        return "вчера"
    elif days < 30:
        return f"{days} дней"
    elif days < 365:
        months = days // 30
        return f"{months} месяцев"
    else:
        years = days // 365
        return f"{years} лет"