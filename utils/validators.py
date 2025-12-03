"""
Валидаторы для финансового бота
"""
from datetime import datetime
from typing import Optional, Tuple


def validate_amount(amount_str: str) -> Tuple[bool, Optional[float], Optional[str]]:
    """
    Валидация суммы

    Returns:
        Tuple[is_valid, amount, error_message]
    """
    try:
        # Заменяем запятые на точки
        amount_str = amount_str.replace(',', '.')

        # Убираем лишние пробелы
        amount_str = amount_str.strip()

        # Проверяем, что это число
        amount = float(amount_str)

        if amount <= 0:
            return False, None, "Сумма должна быть больше 0"

        if amount > 1000000000:  # 1 миллиард
            return False, None, "Сумма слишком большая"

        return True, amount, None

    except ValueError:
        return False, None, "Пожалуйста, введите корректное число"
    except Exception as e:
        return False, None, f"Ошибка: {str(e)}"


def validate_date(date_str: str) -> Tuple[bool, Optional[datetime], Optional[str]]:
    """
    Валидация даты

    Поддерживает форматы:
    - DD.MM.YYYY
    - DD-MM-YYYY
    - DD/MM/YYYY
    - YYYY-MM-DD
    - сегодня, вчера
    """
    date_str = date_str.strip().lower()

    # Специальные случаи
    if date_str == "сегодня":
        return True, datetime.now(), None
    elif date_str == "вчера":
        yesterday = datetime.now().replace(day=datetime.now().day - 1)
        return True, yesterday, None

    try:
        # Пробуем разные форматы
        formats = [
            "%d.%m.%Y", "%d-%m-%Y", "%d/%m/%Y",
            "%Y-%m-%d", "%d.%m.%y", "%d-%m-%y"
        ]

        for fmt in formats:
            try:
                date = datetime.strptime(date_str, fmt)

                # Проверяем, что дата не в будущем
                if date > datetime.now():
                    return False, None, "Дата не может быть в будущем"

                return True, date, None
            except ValueError:
                continue

        return False, None, "Неверный формат даты. Используйте ДД.ММ.ГГГГ"

    except Exception as e:
        return False, None, f"Ошибка: {str(e)}"


def validate_category(category_name: str, max_length: int = 50) -> Tuple[bool, Optional[str], Optional[str]]:
    """
    Валидация названия категории
    """
    category_name = category_name.strip()

    if not category_name:
        return False, None, "Название категории не может быть пустым"

    if len(category_name) > max_length:
        return False, None, f"Название категории должно быть не длиннее {max_length} символов"

    # Запрещенные символы
    forbidden_chars = ['<', '>', '&', '"', "'", '\\', '/', ';']
    for char in forbidden_chars:
        if char in category_name:
            return False, None, f"Название содержит запрещенный символ: {char}"

    return True, category_name, None