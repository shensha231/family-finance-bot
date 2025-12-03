# handlers/all_buttons.py
from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardRemove
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
import logging
from decimal import Decimal
import re
import secrets  # ДОБАВЛЕНО
import string  # ДОБАВЛЕНО
from datetime import datetime  # ДОБАВЛЕНО

logger = logging.getLogger(__name__)
router = Router()


# ========== СОСТОЯНИЯ ДЛЯ СОЗДАНИЯ СЕМЬИ ==========
class CreateFamilyStates(StatesGroup):
    """Состояния для создания семьи"""
    waiting_for_family_name = State()  # Ожидание названия семьи
    waiting_for_family_budget = State()  # Ожидание начального бюджета
    waiting_for_currency = State()  # Ожидание валюты
    waiting_for_confirmation = State()  # Ожидание подтверждения


# ========== ФУНКЦИЯ ГЕНЕРАЦИИ КОДА СЕМЬИ ==========
def generate_family_code(length=8):
    """Генерация случайного кода семьи (например: A1B2C3D4)"""
    alphabet = string.ascii_uppercase + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


# Вспомогательная функция для форматирования суммы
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
    except Exception:
        raise ValueError("Неверный формат суммы")


# ========== ГЛАВНОЕ МЕНЮ ==========
@router.message(F.text == "💰 Транзакции")
async def transactions_menu(message: Message):
    from bot.keyboards.transactions import get_transactions_keyboard
    await message.answer(
        "💼 *Управление транзакции*",
        reply_markup=get_transactions_keyboard()
    )


@router.message(F.text == "👨‍👩‍👧‍👦 Семья")
async def family_menu(message: Message, state: FSMContext):
    """Меню семьи с очисткой FSM"""
    await state.clear()  # ОЧИЩАЕМ ВСЕ АКТИВНЫЕ СОСТОЯНИЯ FSM
    from bot.keyboards.family import get_family_keyboard
    await message.answer(
        "👨‍👩‍👧‍👦 *Семейный бюджет*",
        reply_markup=get_family_keyboard()
    )


@router.message(F.text == "🎯 Цели")
async def goals_menu(message: Message):
    from bot.keyboards.goals import get_goals_keyboard
    await message.answer(
        "🎯 *Финансовые цели*",
        reply_markup=get_goals_keyboard()
    )


@router.message(F.text == "📊 Аналитика")
async def analytics_menu(message: Message):
    from bot.keyboards.analysis import get_analysis_keyboard
    await message.answer(
        "📊 *Аналитика и отчеты*",
        reply_markup=get_analysis_keyboard()
    )


@router.message(F.text == "🤖 AI Советы")
async def ai_menu(message: Message):
    from bot.keyboards.ai import get_ai_keyboard
    await message.answer(
        "🤖 *AI Финансовый помощник*\n\n"
        "*Статус:* ✅ Готов помочь\n\n"
        "*Что умеет:*\n"
        "• 💡 Давать персонализированные финансовые советы\n"
        "• 📊 Анализировать ваши расходы\n"
        "• 🎯 Помогать с постановкой целей\n"
        "• 💰 Оптимизировать бюджет\n"
        "• 📈 Давать инвестиционные рекомендации\n\n"
        "Выберите действие ниже 👇",
        reply_markup=get_ai_keyboard()
    )


# ========== ТРАНЗАКЦИИ ПОДМЕНЮ ==========
@router.message(F.text == "💵 Добавить доход")
async def start_add_income(message: Message, state: FSMContext):
    """Начать добавление дохода"""
    await state.clear()  # Очищаем предыдущее состояние

    from bot.core.states import IncomeStates
    await state.set_state(IncomeStates.waiting_for_amount)

    await message.answer(
        "💰 *Добавление дохода*\n\n"
        "📝 *Шаг 1 из 3: Введите сумму*\n\n"
        "Введите сумму в рублях:\n"
        "Примеры: 15000, 2500.50, 100000\n\n"
        "💡 Можно использовать точку или запятую",
        reply_markup=ReplyKeyboardRemove()  # Убираем клавиатуру для ввода числа
    )


@router.message(F.text == "💸 Добавить расход")
async def start_add_expense(message: Message, state: FSMContext):
    """Начать добавление расхода"""
    await state.clear()

    from bot.core.states import ExpenseStates
    await state.set_state(ExpenseStates.waiting_for_amount)

    await message.answer(
        "💳 *Добавление расхода*\n\n"
        "📝 *Шаг 1 из 3: Введите сумму*\n\n"
        "Введите сумму в рублях:\n"
        "Примеры: 1500, 250.50, 10000\n\n"
        "💡 Можно использовать точку или запятую",
        reply_markup=ReplyKeyboardRemove()
    )


@router.message(F.text == "📋 История операций")
async def history(message: Message):
    await message.answer(
        "📜 *История транзакций*\n\n"
        "Используйте команду:\n"
        "`/history` или `/history month`\n\n"
        "Или перейдите в раздел 'Аналитика' для подробных отчетов."
    )


@router.message(F.text == "📂 Категории")
async def categories(message: Message):
    await message.answer(
        "🏷️ *Управление категориями*\n\n"
        "Используйте команды:\n"
        "`/categories` - список категорий\n"
        "`/add_category Еда` - добавить категорию\n"
        "`/edit_category` - редактировать категории"
    )


@router.message(F.text == "🔄 Регулярные платежи")
async def recurring(message: Message):
    await message.answer(
        "🔄 *Регулярные платежи*\n\n"
        "Функция в разработке...\n"
        "Скоро вы сможете настроить автоматическое добавление регулярных платежей."
    )


# ========== СЕМЬЯ ПОДМЕНЮ ==========
@router.message(F.text == "👥 Участники")
async def family_members(message: Message):
    await message.answer(
        "👥 *Участники семьи*\n\n"
        "Используйте команду:\n"
        "`/family_members`\n\n"
        "Или перейдите в настройки семьи для управления участниками."
    )


@router.message(F.text == "📊 Общий бюджет")
async def family_budget(message: Message):
    await message.answer(
        "📊 *Общий бюджет семьи*\n\n"
        "Используйте команду:\n"
        "`/family_budget`\n\n"
        "Просматривайте общие доходы и расходы всех участников семьи."
    )


@router.message(F.text == "👑 Права доступа")
async def permissions(message: Message):
    await message.answer(
        "👑 *Права доступа*\n\n"
        "Функция в разработке...\n"
        "Скоро вы сможете управлять правами доступа участников семьи."
    )


# ========== СОЗДАНИЕ СЕМЬИ (FSM ДИАЛОГ) ==========
@router.message(F.text == "🏠 Создать семью")
async def start_create_family(message: Message, state: FSMContext):
    """Начало создания семьи (FSM диалог)"""
    # TODO: Здесь нужно добавить проверку есть ли уже семья
    # existing_family = await db.get_user_family(message.from_user.id)
    # if existing_family:
    #     await message.answer("У вас уже есть семья!")
    #     return

    await state.clear()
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


@router.message(CreateFamilyStates.waiting_for_family_name)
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


@router.message(CreateFamilyStates.waiting_for_family_budget)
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

    except ValueError:
        await message.answer(
            "❌ *Ошибка!*\n\n"
            "Пожалуйста, введите корректную сумму:\n"
            "Примеры: 50000, 100000, 250000",
            parse_mode="Markdown"
        )


@router.message(CreateFamilyStates.waiting_for_currency)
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


@router.message(CreateFamilyStates.waiting_for_confirmation)
async def process_family_confirmation(message: Message, state: FSMContext):
    """Обработка подтверждения создания семьи с сохранением в БД"""
    confirmation = message.text.strip().upper()

    if confirmation in ['ДА', 'YES', 'CONFIRM', 'ПОДТВЕРЖДАЮ']:
        # Получаем данные
        data = await state.get_data()

        # Генерируем уникальный код семьи
        family_code = generate_family_code()

        await state.clear()

        from bot.keyboards.family import get_family_keyboard

        # ЗДЕСЬ БУДЕТ СОХРАНЕНИЕ В БАЗУ ДАННЫХ
        # TODO: Реализовать сохранение семьи в БД с кодом family_code

        await message.answer(
            "🎉 *Семья успешно создана!*\n\n"
            f"🏠 *Название:* {data['family_name']}\n"
            f"💰 *Начальный бюджет:* {data['budget']:,.2f} {data['currency']}\n"
            f"🔑 *Код приглашения:* `{family_code}`\n"
            f"👑 *Вы назначены администратором*\n\n"
            f"📱 *Что теперь делать:*\n"
            f"1. Отправьте код `{family_code}` участникам\n"
            f"2. Они могут присоединиться через кнопку '🔗 Присоединиться'\n"
            f"3. Начните вести общий бюджет\n"
            f"4. Приглашайте участников через '👥 Участники'\n\n"
            f"⚠️ *Сохраните код приглашения!*",
            parse_mode="Markdown",
            reply_markup=get_family_keyboard()
        )

        logger.info(
            f"Создана семья: {data['family_name']}, код: {family_code}, бюджет: {data['budget']} {data['currency']}")

    elif confirmation in ['НЕТ', 'NO', 'CANCEL', 'ОТМЕНА']:
        await state.clear()
        from bot.keyboards.family import get_family_keyboard
        await message.answer(
            "❌ *Создание семьи отменено*\n\n"
            "Возвращаемся в меню семьи.",
            parse_mode="Markdown",
            reply_markup=get_family_keyboard()
        )
    else:
        await message.answer(
            "❓ *Не понял ответ*\n\n"
            "Введите 'ДА' для создания семьи или 'НЕТ' для отмены:",
            parse_mode="Markdown"
        )


@router.message(F.text == "🔗 Присоединиться")
async def join_family(message: Message):
    await message.answer(
        "🔗 *Присоединение к семье*\n\n"
        "Используйте команду:\n"
        "`/join КОД_СЕМЬИ`\n\n"
        "Пример:\n"
        "`/join A1B2C3D4`\n\n"
        "Код приглашения можно получить у создателя семьи."
    )


# ========== ЦЕЛИ ПОДМЕНЮ ==========
@router.message(F.text == "🎯 Новую цель")
async def new_goal(message: Message):
    await message.answer(
        "🎯 *Создание цели*\n\n"
        "Используйте команду:\n"
        "`/new_goal`\n\n"
        "Или нажмите кнопку 'Создать цель' для пошагового создания финансовой цели."
    )


@router.message(F.text == "📈 Мои цели")
async def my_goals(message: Message):
    await message.answer(
        "📈 *Мои цели*\n\n"
        "Используйте команду:\n"
        "`/my_goals`\n\n"
        "Просматривайте все ваши финансовые цели и отслеживайте прогресс."
    )


@router.message(F.text == "💰 Внести средства")
async def add_to_goal(message: Message):
    await message.answer(
        "💰 *Внесение средств в цель*\n\n"
        "Используйте команду:\n"
        "`/goal_add`\n\n"
        "Или выберите цель и укажите сумму для внесения."
    )


@router.message(F.text == "🏆 Достижения")
async def achievements(message: Message):
    await message.answer(
        "🏆 *Достижения*\n\n"
        "Функция в разработке...\n"
        "Скоро вы сможете отслеживать свои финансовые достижения и получать награды."
    )


# ========== АНАЛИТИКА ПОДМЕНЮ ==========
@router.message(F.text == "📅 Отчет за месяц")
async def monthly_report(message: Message):
    await message.answer(
        "📊 *Отчет за месяц*\n\n"
        "Используйте команду:\n"
        "`/report month`\n\n"
        "Получите детальный отчет по доходам и расходам за текущий месяц."
    )


@router.message(F.text == "📊 Статистика")
async def statistics(message: Message):
    await message.answer(
        "📊 *Статистика*\n\n"
        "Используйте команду:\n"
        "`/stats`\n\n"
        "Просматривайте общую статистику по вашим финансам."
    )


@router.message(F.text == "📈 Графики")
async def charts(message: Message):
    await message.answer(
        "📈 *Графики*\n\n"
        "Используйте команду:\n"
        "`/charts`\n\n"
        "Визуализируйте свои доходы и расходы с помощью графиков."
    )


@router.message(F.text == "🔮 Прогноз")
async def forecast(message: Message):
    await message.answer(
        "🔮 *Прогноз*\n\n"
        "Используйте команду:\n"
        "`/forecast`\n\n"
        "Получите прогноз ваших финансов на основе исторических данных."
    )


@router.message(F.text == "📁 Экспорт")
async def export(message: Message):
    await message.answer(
        "📁 *Экспорт данных*\n\n"
        "Функция в разработке...\n"
        "Скоро вы сможете экспортировать свои финансовые данные в Excel/CSV."
    )


# ========== КНОПКА НАЗАД ==========
@router.message(F.text == "🔙 Назад")
async def back_to_main(message: Message, state: FSMContext):
    from bot.keyboards.main import get_main_keyboard
    await state.clear()
    await message.answer(
        "↩️ Возвращаемся в главное меню",
        reply_markup=get_main_keyboard()
    )


# ========== ОБЩИЕ КОМАНДЫ ==========
@router.message(F.text == "📋 Все команды")
async def all_commands(message: Message):
    commands = """
    📋 *Все доступные команды:*

    *Основные:*
    /start - Начать работу
    /help - Помощь
    /test - Проверка работы бота

    *Транзакции:*
    /add - Добавить транзакцию
    /history [период] - История транзакций
    /categories - Мои категории

    *Семья:*
    /create_family [название] - Создать семью
    /family_members - Участники семьи
    /family_budget - Общий бюджет

    *Цели:*
    /new_goal - Создать цель
    /my_goals - Мои цели
    /goal_add - Внести средства в цель

    *Аналитика:*
    /stats - Статистика
    /report [период] - Отчет
    /charts - Графики
    /forecast - Прогноз

    *AI Помощник:*
    /ai_question - Задать вопрос AI
    /advice - Получить совет
    /analyze - Анализ расходов
    """

    await message.answer(commands)


# ========== ПРОСТОЙ ОБРАБОТЧИК КОМАНДЫ /ADD ==========
@router.message(Command("add"))
async def quick_add(message: Message):
    from bot.keyboards.transactions import get_transactions_keyboard
    await message.answer(
        "💼 *Добавление транзакции*\n\n"
        "Выберите тип транзакции:",
        reply_markup=get_transactions_keyboard()
    )


# ========== ОБРАБОТЧИК КОМАНДЫ /CREATE_FAMILY ==========
@router.message(Command("create_family"))
async def handle_create_family_command(message: Message, state: FSMContext):
    """Обработчик команды /create_family - запускает FSM диалог"""
    # Очищаем все предыдущие состояния
    await state.clear()

    # Проверяем есть ли аргументы
    args = message.text.split(maxsplit=1)

    if len(args) > 1:
        # Если передано название в команде
        family_name = args[1].strip()

        # Проверяем длину названия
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

        await state.update_data(family_name=family_name)
        await state.set_state(CreateFamilyStates.waiting_for_family_budget)

        await message.answer(
            f"✅ *Название:* {family_name}\n\n"
            f"💰 *Шаг 2 из 4: Введите начальный бюджет*\n\n"
            f"Введите начальный бюджет семьи в рублях:\n"
            f"Примеры: 50000, 100000, 250000\n\n"
            f"💡 Можно использовать точку или запятую для копеек",
            parse_mode="Markdown",
            reply_markup=ReplyKeyboardRemove()
        )
    else:
        # Запускаем обычный FSM диалог (без названия)
        await start_create_family(message, state)


# ========== ОТМЕНА ДЛЯ FSM ДИАЛОГОВ ==========
@router.message(F.text.lower().in_(["отмена", "cancel", "/cancel", "стоп", "stop"]))
async def cancel_handler(message: Message, state: FSMContext):
    """Отмена текущего действия FSM"""
    current_state = await state.get_state()

    if current_state is None:
        await message.answer(
            "ℹ️ Нет активных действий для отмены.",
            parse_mode="Markdown"
        )
        return

    await state.clear()

    # Возвращаемся в соответствующее меню
    if "CreateFamilyStates" in str(current_state):
        from bot.keyboards.family import get_family_keyboard
        await message.answer(
            "❌ *Создание семьи отменено*\n\n"
            "Возвращаемся в меню семьи.",
            reply_markup=get_family_keyboard(),
            parse_mode="Markdown"
        )
    elif "IncomeStates" in str(current_state) or "ExpenseStates" in str(current_state):
        from bot.keyboards.transactions import get_transactions_keyboard
        await message.answer(
            "❌ *Добавление транзакции отменено*\n\n"
            "Возвращаемся в меню транзакций.",
            reply_markup=get_transactions_keyboard(),
            parse_mode="Markdown"
        )
    else:
        from bot.keyboards.main import get_main_keyboard
        await message.answer(
            "❌ *Действие отменено*\n\n"
            "Возвращаемся в главное меню.",
            reply_markup=get_main_keyboard(),
            parse_mode="Markdown"
        )