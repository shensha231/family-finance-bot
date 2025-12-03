# handlers/transactions_handlers.py
from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter
import logging
from decimal import Decimal
import re

from keyboards import (
    get_main_menu_keyboard,
    get_transactions_menu_keyboard
)
from states.transactions import AddIncomeStates, AddExpenseStates

logger = logging.getLogger(__name__)
router = Router()


# ========== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ==========

def format_amount(amount_str: str) -> Decimal:
    """Форматирование суммы с учетом разных форматов ввода"""
    try:
        # Заменяем запятые на точки для десятичных
        cleaned = amount_str.replace(',', '.').replace(' ', '')

        # Удаляем все кроме цифр и точки
        cleaned = re.sub(r'[^\d.]', '', cleaned)

        if not cleaned:
            raise ValueError("Пустая сумма")

        amount = Decimal(cleaned)
        if amount <= 0:
            raise ValueError("Сумма должна быть положительной")

        return amount
    except Exception as e:
        logger.error(f"Ошибка форматирования суммы {amount_str}: {e}")
        raise


def get_category_keyboard(categories: list) -> str:
    """Создать клавиатуру категорий"""
    keyboard_text = ""
    for i, category in enumerate(categories, 1):
        keyboard_text += f"{i}. {category}\n"
    return keyboard_text


# Предопределенные категории (позже можно загружать из БД)
INCOME_CATEGORIES = ["Зарплата", "Фриланс", "Инвестиции", "Подарок", "Возврат долга", "Прочий доход"]
EXPENSE_CATEGORIES = ["Продукты", "Транспорт", "ЖКХ", "Развлечения", "Одежда", "Здоровье", "Образование",
                      "Прочие расходы"]


# ========== НАВИГАЦИЯ ==========

@router.message(F.text == "💼 Транзакции")
async def show_transactions_menu(message: Message, state: FSMContext):
    """Показать меню транзакций"""
    await state.clear()  # Очищаем состояние
    await message.answer(
        "💼 *Управление транзакциями*\n\n"
        "Выберите действие:",
        reply_markup=get_transactions_menu_keyboard(),
        parse_mode="Markdown"
    )


@router.message(F.text == "⬅️ Назад")
async def back_to_main_from_transactions(message: Message, state: FSMContext):
    """Вернуться в главное меню"""
    await state.clear()
    await message.answer(
        "🏠 *Главное меню*\n\n"
        "Выберите раздел:",
        reply_markup=get_main_menu_keyboard(),
        parse_mode="Markdown"
    )


# ========== ДОБАВЛЕНИЕ ДОХОДА (FSM) ==========

@router.message(F.text == "💵 Добавить доход")
async def start_add_income(message: Message, state: FSMContext):
    """Начало добавления дохода"""
    await state.set_state(AddIncomeStates.waiting_for_amount)
    await message.answer(
        "💰 *Добавление дохода*\n\n"
        "📝 *Шаг 1 из 3: Введите сумму*\n\n"
        "Введите сумму в рублях:\n"
        "Примеры: 15000, 2500.50, 100000\n\n"
        "💡 Можно использовать точку или запятую",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove()  # Убираем клавиатуру для ввода
    )


@router.message(StateFilter(AddIncomeStates.waiting_for_amount))
async def process_income_amount(message: Message, state: FSMContext):
    """Обработка суммы дохода"""
    try:
        amount = format_amount(message.text)

        # Сохраняем сумму в состоянии
        await state.update_data(amount=amount)

        # Переходим к выбору категории
        await state.set_state(AddIncomeStates.waiting_for_category)

        await message.answer(
            f"💰 *Сумма:* {amount:,.2f} руб.\n\n"
            f"🏷️ *Шаг 2 из 3: Выберите категорию*\n\n"
            f"Выберите категорию дохода:\n\n"
            f"{get_category_keyboard(INCOME_CATEGORIES)}\n"
            f"Или введите свою категорию",
            parse_mode="Markdown"
        )

    except ValueError as e:
        await message.answer(
            "❌ *Ошибка!*\n\n"
            "Пожалуйста, введите корректную сумму:\n"
            "Примеры: 15000, 2500.50, 100000",
            parse_mode="Markdown"
        )


@router.message(StateFilter(AddIncomeStates.waiting_for_category))
async def process_income_category(message: Message, state: FSMContext):
    """Обработка категории дохода"""
    category = message.text.strip()

    # Проверяем, выбрана ли категория из списка по номеру
    if category.isdigit() and 1 <= int(category) <= len(INCOME_CATEGORIES):
        category = INCOME_CATEGORIES[int(category) - 1]

    # Сохраняем категорию в состоянии
    await state.update_data(category=category)

    # Переходим к описанию
    await state.set_state(AddIncomeStates.waiting_for_description)

    data = await state.get_data()

    await message.answer(
        f"💰 *Сумма:* {data['amount']:,.2f} руб.\n"
        f"🏷️ *Категория:* {category}\n\n"
        f"📝 *Шаг 3 из 3: Введите описание*\n\n"
        f"Введите описание дохода:\n"
        f"Примеры: Зарплата за январь, Фриланс проект, Дивиденды\n\n"
        f"Или отправьте 'Пропустить' для сохранения без описания",
        parse_mode="Markdown"
    )


@router.message(StateFilter(AddIncomeStates.waiting_for_description))
async def process_income_description(message: Message, state: FSMContext):
    """Обработка описания дохода и сохранение"""
    description = message.text.strip()

    if description.lower() == 'пропустить':
        description = "Без описания"

    # Получаем все данные из состояния
    data = await state.get_data()
    amount = data['amount']
    category = data['category']

    # ЗДЕСЬ БУДЕТ СОХРАНЕНИЕ В БАЗУ ДАННЫХ
    # TODO: Добавить сохранение в БД

    # Очищаем состояние
    await state.clear()

    await message.answer(
        "✅ *Доход успешно добавлен!*\n\n"
        f"💰 *Сумма:* {amount:,.2f} руб.\n"
        f"🏷️ *Категория:* {category}\n"
        f"📝 *Описание:* {description}\n\n"
        f"💾 Данные сохранены в системе",
        parse_mode="Markdown",
        reply_markup=get_transactions_menu_keyboard()
    )

    logger.info(f"Добавлен доход: {amount} руб, категория: {category}, описание: {description}")


# ========== ДОБАВЛЕНИЕ РАСХОДА (FSM) ==========

@router.message(F.text == "💸 Добавить расход")
async def start_add_expense(message: Message, state: FSMContext):
    """Начало добавления расхода"""
    await state.set_state(AddExpenseStates.waiting_for_amount)
    await message.answer(
        "💳 *Добавление расхода*\n\n"
        "📝 *Шаг 1 из 3: Введите сумму*\n\n"
        "Введите сумму в рублях:\n"
        "Примеры: 1500, 250.50, 5000\n\n"
        "💡 Можно использовать точку или запятую",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove()
    )


@router.message(StateFilter(AddExpenseStates.waiting_for_amount))
async def process_expense_amount(message: Message, state: FSMContext):
    """Обработка суммы расхода"""
    try:
        amount = format_amount(message.text)

        await state.update_data(amount=amount)
        await state.set_state(AddExpenseStates.waiting_for_category)

        await message.answer(
            f"💳 *Сумма:* {amount:,.2f} руб.\n\n"
            f"🏷️ *Шаг 2 из 3: Выберите категорию*\n\n"
            f"Выберите категорию расхода:\n\n"
            f"{get_category_keyboard(EXPENSE_CATEGORIES)}\n"
            f"Или введите свою категорию",
            parse_mode="Markdown"
        )

    except ValueError as e:
        await message.answer(
            "❌ *Ошибка!*\n\n"
            "Пожалуйста, введите корректную сумму:\n"
            "Примеры: 1500, 250.50, 5000",
            parse_mode="Markdown"
        )


@router.message(StateFilter(AddExpenseStates.waiting_for_category))
async def process_expense_category(message: Message, state: FSMContext):
    """Обработка категории расхода"""
    category = message.text.strip()

    if category.isdigit() and 1 <= int(category) <= len(EXPENSE_CATEGORIES):
        category = EXPENSE_CATEGORIES[int(category) - 1]

    await state.update_data(category=category)
    await state.set_state(AddExpenseStates.waiting_for_description)

    data = await state.get_data()

    await message.answer(
        f"💳 *Сумма:* {data['amount']:,.2f} руб.\n"
        f"🏷️ *Категория:* {category}\n\n"
        f"📝 *Шаг 3 из 3: Введите описание*\n\n"
        f"Введите описание расхода:\n"
        f"Примеры: Покупка продуктов, Оплата ЖКХ, Бензин\n\n"
        f"Или отправьте 'Пропустить' для сохранения без описания",
        parse_mode="Markdown"
    )


@router.message(StateFilter(AddExpenseStates.waiting_for_description))
async def process_expense_description(message: Message, state: FSMContext):
    """Обработка описания расхода и сохранение"""
    description = message.text.strip()

    if description.lower() == 'пропустить':
        description = "Без описания"

    data = await state.get_data()
    amount = data['amount']
    category = data['category']

    # ЗДЕСЬ БУДЕТ СОХРАНЕНИЕ В БАЗУ ДАННЫХ
    # TODO: Добавить сохранение в БД

    await state.clear()

    await message.answer(
        "✅ *Расход успешно добавлен!*\n\n"
        f"💳 *Сумма:* {amount:,.2f} руб.\n"
        f"🏷️ *Категория:* {category}\n"
        f"📝 *Описание:* {description}\n\n"
        f"💾 Данные сохранены в системе",
        parse_mode="Markdown",
        reply_markup=get_transactions_menu_keyboard()
    )

    logger.info(f"Добавлен расход: {amount} руб, категория: {category}, описание: {description}")


# ========== ДРУГИЕ КНОПКИ ТРАНЗАКЦИЙ ==========

@router.message(F.text == "📋 История операций")
async def show_history(message: Message):
    """Показать историю операций"""
    await message.answer(
        "📜 *История транзакций*\n\n"
        "🔄 Загрузка данных...\n\n"
        "Скоро здесь появится история ваших операций.\n"
        "Сначала добавьте несколько доходов и расходов!",
        reply_markup=get_transactions_menu_keyboard(),
        parse_mode="Markdown"
    )


@router.message(F.text == "🔄 Регулярные платежи")
async def recurring_payments(message: Message):
    """Регулярные платежи"""
    await message.answer(
        "🔄 *Регулярные платежи*\n\n"
        "⚙️ Этот функционал в разработке.\n"
        "Скоро вы сможете настраивать автоматические платежи!",
        reply_markup=get_transactions_menu_keyboard(),
        parse_mode="Markdown"
    )


@router.message(F.text == "📂 Категории")
async def manage_categories(message: Message):
    """Управление категориями"""
    await message.answer(
        "🏷️ *Управление категориями*\n\n"
        "📊 *Доходы:*\n"
        f"{get_category_keyboard(INCOME_CATEGORIES)}\n"
        "📊 *Расходы:*\n"
        f"{get_category_keyboard(EXPENSE_CATEGORIES)}\n\n"
        "🔧 Редактирование категорий скоро будет доступно!",
        reply_markup=get_transactions_menu_keyboard(),
        parse_mode="Markdown"
    )


# ========== ОТМЕНА ВВОДА ==========

@router.message(F.text.lower().in_(["отмена", "cancel", "/cancel"]))
async def cancel_handler(message: Message, state: FSMContext):
    """Отмена текущего действия"""
    current_state = await state.get_state()

    if current_state is None:
        await message.answer(
            "ℹ️ Нет активных действий для отмены.",
            reply_markup=get_transactions_menu_keyboard(),
            parse_mode="Markdown"
        )
        return

    await state.clear()
    await message.answer(
        "❌ Действие отменено.\n"
        "Возвращаемся в меню транзакций.",
        reply_markup=get_transactions_menu_keyboard(),
        parse_mode="Markdown"
    )