# handlers/family_handlers.py
from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter
import logging
from decimal import Decimal
import re

from keyboards import (
    get_main_menu_keyboard,
    get_family_menu_keyboard
)
from states.family import CreateFamilyStates

logger = logging.getLogger(__name__)
router = Router()


# ========== НАВИГАЦИЯ ==========

@router.message(F.text == "👨‍👩‍👧‍👦 Семья")
async def show_family_menu(message: Message, state: FSMContext):
    """Показать меню семьи"""
    await state.clear()
    await message.answer(
        "👨‍👩‍👧‍👦 *Семейный бюджет*\n\n"
        "Управление общими финансами семьи:",
        reply_markup=get_family_menu_keyboard(),
        parse_mode="Markdown"
    )


# ========== СОЗДАНИЕ СЕМЬИ (FSM ДИАЛОГ) ==========

@router.message(F.text == "🏠 Создать семью")
async def start_create_family(message: Message, state: FSMContext):
    """Начало создания семьи (FSM диалог)"""
    await state.set_state(CreateFamilyStates.waiting_for_family_name)
    await message.answer(
        "🏠 *Создание семьи*\n\n"
        "📝 *Шаг 1 из 4: Введите название семьи*\n\n"
        "Введите название вашей семьи:\n"
        "Примеры: Семья Ивановых, Наш Дом, Бюджет семьи Петровых\n\n"
        "💡 Название должно быть уникальным",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove()
    )


@router.message(StateFilter(CreateFamilyStates.waiting_for_family_name))
async def process_family_name(message: Message, state: FSMContext):
    """Обработка названия семьи"""
    family_name = message.text.strip()

    if len(family_name) < 3:
        await message.answer(
            "❌ *Название слишком короткое!*\n\n"
            "Введите название семьи (минимум 3 символа):",
            parse_mode="Markdown"
        )
        return

    if len(family_name) > 50:
        await message.answer(
            "❌ *Название слишком длинное!*\n\n"
            "Введите название семьи (максимум 50 символов):",
            parse_mode="Markdown"
        )
        return

    # Сохраняем название
    await state.update_data(family_name=family_name)

    # Переходим к бюджету
    await state.set_state(CreateFamilyStates.waiting_for_family_budget)

    await message.answer(
        f"✅ *Название:* {family_name}\n\n"
        f"💰 *Шаг 2 из 4: Введите начальный бюджет*\n\n"
        f"Введите начальный бюджет семьи в рублях:\n"
        f"Примеры: 50000, 100000, 250000\n\n"
        f"💡 Можно использовать точку или запятую для копеек",
        parse_mode="Markdown"
    )


def format_amount_family(amount_str: str) -> Decimal:
    """Форматирование суммы для семьи"""
    try:
        cleaned = amount_str.replace(',', '.').replace(' ', '')
        cleaned = re.sub(r'[^\d.]', '', cleaned)

        if not cleaned:
            raise ValueError("Пустая сумма")

        amount = Decimal(cleaned)
        if amount <= 0:
            raise ValueError("Сумма должна быть положительной")

        return amount
    except Exception as e:
        raise ValueError(f"Неверный формат суммы: {e}")


@router.message(StateFilter(CreateFamilyStates.waiting_for_family_budget))
async def process_family_budget(message: Message, state: FSMContext):
    """Обработка бюджета семьи"""
    try:
        amount = format_amount_family(message.text)

        # Сохраняем бюджет
        await state.update_data(budget=amount)

        # Переходим к валюте
        await state.set_state(CreateFamilyStates.waiting_for_currency)

        await message.answer(
            f"✅ *Начальный бюджет:* {amount:,.2f} руб.\n\n"
            f"💰 *Шаг 3 из 4: Выберите валюту*\n\n"
            f"Выберите основную валюту семьи:\n\n"
            f"1. RUB - Российский рубль 🇷🇺\n"
            f"2. USD - Доллар США 🇺🇸\n"
            f"3. EUR - Евро 🇪🇺\n"
            f"4. KZT - Казахстанский тенге 🇰🇿\n\n"
            f"Введите номер или код валюты:",
            parse_mode="Markdown"
        )

    except ValueError as e:
        await message.answer(
            "❌ *Ошибка!*\n\n"
            "Пожалуйста, введите корректную сумму:\n"
            "Примеры: 50000, 100000, 250000",
            parse_mode="Markdown"
        )


@router.message(StateFilter(CreateFamilyStates.waiting_for_currency))
async def process_family_currency(message: Message, state: FSMContext):
    """Обработка валюты семьи"""
    currency_input = message.text.strip().upper()

    # Маппинг валют
    currency_map = {
        '1': 'RUB', 'RUB': 'RUB', 'РУБЛЬ': 'RUB', 'РУБ': 'RUB',
        '2': 'USD', 'USD': 'USD', 'ДОЛЛАР': 'USD', '$': 'USD',
        '3': 'EUR', 'EUR': 'EUR', 'ЕВРО': 'EUR', '€': 'EUR',
        '4': 'KZT', 'KZT': 'KZT', 'ТЕНГЕ': 'KZT', 'ТЕНГ': 'KZT'
    }

    currency = currency_map.get(currency_input)

    if not currency:
        await message.answer(
            "❌ *Неверная валюта!*\n\n"
            "Выберите валюту из списка:\n\n"
            "1. RUB - Российский рубль 🇷🇺\n"
            "2. USD - Доллар США 🇺🇸\n"
            "3. EUR - Евро 🇪🇺\n"
            "4. KZT - Казахстанский тенге 🇰🇿\n\n"
            "Введите номер или код валюты:",
            parse_mode="Markdown"
        )
        return

    # Сохраняем валюту
    await state.update_data(currency=currency)

    # Получаем все данные
    data = await state.get_data()

    # Переходим к подтверждению
    await state.set_state(CreateFamilyStates.waiting_for_confirmation)

    currency_symbols = {
        'RUB': '🇷🇺 RUB',
        'USD': '🇺🇸 USD',
        'EUR': '🇪🇺 EUR',
        'KZT': '🇰🇿 KZT'
    }

    await message.answer(
        f"✅ *Подтверждение создания семьи*\n\n"
        f"📋 *Данные для создания:*\n"
        f"🏠 *Название:* {data['family_name']}\n"
        f"💰 *Бюджет:* {data['budget']:,.2f} {currency_symbols[currency]}\n"
        f"👑 *Создатель:* Вы\n\n"
        f"📝 *Шаг 4 из 4: Подтвердите создание*\n\n"
        f"Введите 'ДА' для создания семьи или 'НЕТ' для отмены:",
        parse_mode="Markdown"
    )


@router.message(StateFilter(CreateFamilyStates.waiting_for_confirmation))
async def process_family_confirmation(message: Message, state: FSMContext):
    """Обработка подтверждения создания семьи"""
    confirmation = message.text.strip().upper()

    if confirmation in ['ДА', 'YES', 'CONFIRM', 'ПОДТВЕРЖДАЮ']:
        # Получаем данные
        data = await state.get_data()

        # ЗДЕСЬ БУДЕТ СОХРАНЕНИЕ В БАЗУ ДАННЫХ
        # TODO: Сохранить семью в БД

        await state.clear()

        await message.answer(
            "🎉 *Семья успешно создана!*\n\n"
            f"🏠 *Название:* {data['family_name']}\n"
            f"💰 *Начальный бюджет:* {data['budget']:,.2f} {data['currency']}\n"
            f"👑 *Вы назначены администратором*\n\n"
            f"📱 Теперь вы можете:\n"
            f"• Пригласить участников\n"
            f"• Настроить права доступа\n"
            f"• Вести общий бюджет\n\n"
            f"💡 Используйте '👥 Участники' для приглашения",
            parse_mode="Markdown",
            reply_markup=get_family_menu_keyboard()
        )

        logger.info(f"Создана семья: {data['family_name']}, бюджет: {data['budget']} {data['currency']}")

    elif confirmation in ['НЕТ', 'NO', 'CANCEL', 'ОТМЕНА']:
        await state.clear()
        await message.answer(
            "❌ *Создание семьи отменено*\n\n"
            "Возвращаемся в меню семьи.",
            parse_mode="Markdown",
            reply_markup=get_family_menu_keyboard()
        )
    else:
        await message.answer(
            "❓ *Не понял ответ*\n\n"
            "Введите 'ДА' для создания семьи или 'НЕТ' для отмены:",
            parse_mode="Markdown"
        )


# ========== ОСТАЛЬНЫЕ ФУНКЦИОНАЛЬНЫЕ КНОПКИ ==========

@router.message(F.text == "👥 Участники")
async def show_family_members(message: Message):
    """Показать участников семьи"""
    await message.answer(
        "👥 *Участники семьи*\n\n"
        "📋 Список участников:\n"
        "1. Вы (Администратор)\n\n"
        "📱 *Пригласить участника:*\n"
        "Используйте кнопку '➕ Присоединиться' в меню семьи\n\n"
        "🔧 *Управление:*\n"
        "• Нажмите на участника для изменения прав\n"
        "• Удалить участника\n"
        "• Назначить администратора",
        reply_markup=get_family_menu_keyboard(),
        parse_mode="Markdown"
    )


@router.message(F.text == "💰 Общий бюджет")
async def show_family_budget(message: Message):
    """Показать общий бюджет семьи"""
    await message.answer(
        "💰 *Общий бюджет семьи*\n\n"
        "📊 *Текущее состояние:*\n"
        "• Общий баланс: 0 руб. (семья не создана)\n"
        "• Доходы: 0 руб.\n"
        "• Расходы: 0 руб.\n\n"
        "🎯 *Для начала работы:*\n"
        "1. Создайте семью\n"
        "2. Пригласите участников\n"
        "3. Начните вести общий бюджет\n\n"
        "💡 Создайте семью используя кнопку '🏠 Создать семью'",
        reply_markup=get_family_menu_keyboard(),
        parse_mode="Markdown"
    )


@router.message(F.text == "🔐 Права доступа")
async def show_access_rights(message: Message):
    """Показать права доступа"""
    await message.answer(
        "🔐 *Права доступа*\n\n"
        "📋 *Уровни доступа в семье:*\n"
        "1. 👑 Администратор - полный доступ\n"
        "2. ✏️ Редактор - добавление транзакций\n"
        "3. 👁️ Наблюдатель - только просмотр\n\n"
        "⚙️ *Настройки доступны после создания семьи*\n\n"
        "💡 Создайте семью чтобы настроить права",
        reply_markup=get_family_menu_keyboard(),
        parse_mode="Markdown"
    )


@router.message(F.text == "➕ Присоединиться")
async def join_family(message: Message):
    """Присоединиться к семье"""
    await message.answer(
        "➕ *Присоединиться к семье*\n\n"
        "📝 *Для присоединения:*\n"
        "1. Получите пригласительный код от администратора семьи\n"
        "2. Введите код в формате:\n"
        "`ABC123DEF456`\n\n"
        "💡 *Или создайте свою семью:*\n"
        "Используйте кнопку '🏠 Создать семью'\n\n"
        "🔑 *Введите пригласительный код:*",
        reply_markup=ReplyKeyboardRemove(),
        parse_mode="Markdown"
    )
    # TODO: Здесь можно добавить FSM для присоединения


# ========== КНОПКА НАЗАД ==========

@router.message(F.text == "⬅️ Назад")
async def back_to_main_from_family(message: Message, state: FSMContext):
    """Вернуться в главное меню"""
    await state.clear()
    await message.answer(
        "🏠 *Главное меню*\n\n"
        "Выберите раздел:",
        reply_markup=get_main_menu_keyboard(),
        parse_mode="Markdown"
    )


# ========== ОТМЕНА ==========

@router.message(F.text.lower().in_(["отмена", "cancel", "/cancel", "стоп", "stop"]))
async def cancel_handler_family(message: Message, state: FSMContext):
    """Отмена текущего действия в меню семьи"""
    current_state = await state.get_state()

    if current_state is None:
        await message.answer(
            "ℹ️ Нет активных действий для отмены.",
            reply_markup=get_family_menu_keyboard(),
            parse_mode="Markdown"
        )
        return

    await state.clear()
    await message.answer(
        "❌ *Действие отменено*\n\n"
        "Возвращаемся в меню семьи.",
        reply_markup=get_family_menu_keyboard(),
        parse_mode="Markdown"
    )