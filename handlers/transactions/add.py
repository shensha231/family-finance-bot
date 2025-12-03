"""
Добавление новых транзакций
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder, KeyboardButton
from database.db import Database
import logging
from datetime import datetime
from typing import Optional

logger = logging.getLogger(__name__)
router = Router()

# FSM для добавления транзакций
class TransactionStates(StatesGroup):
    waiting_for_type = State()
    waiting_for_amount = State()
    waiting_for_category = State()
    waiting_for_description = State()
    editing_transaction = State()


@router.message(Command("add"))
@router.message(F.text == "➕ Добавить")
async def cmd_add_transaction(message: Message, state: FSMContext):
    """Начать добавление транзакции"""
    await state.set_state(TransactionStates.waiting_for_type)

    builder = ReplyKeyboardBuilder()

    types = [
        ("💰 Доход", "income"),
        ("💳 Расход", "expense"),
        ("🔙 Назад", "back")
    ]

    for text, data in types:
        builder.add(KeyboardButton(text=text))

    builder.adjust(2)

    await message.answer(
        "📊 *Добавление транзакции*\n\n"
        "Выберите тип транзакции:",
        reply_markup=builder.as_markup(resize_keyboard=True)
    )


@router.message(TransactionStates.waiting_for_type, F.text.in_(["💰 Доход", "💳 Расход"]))
async def process_transaction_type(message: Message, state: FSMContext):
    """Обработка типа транзакции"""
    transaction_type = "income" if message.text == "💰 Доход" else "expense"

    await state.update_data(transaction_type=transaction_type)
    await state.set_state(TransactionStates.waiting_for_amount)

    type_text = "дохода" if transaction_type == "income" else "расхода"

    await message.answer(
        f"💰 *Сумма {type_text}*\n\n"
        f"Введите сумму в рублях:\n\n"
        f"Примеры:\n"
        f"• 1500 (за продукты)\n"
        f"• 25000 (зарплата)\n"
        f"• 500.50 (кофе с собой)\n\n"
        f"Можно использовать точку или запятую:",
        reply_markup=None  # Убираем клавиатуру для ввода числа
    )


@router.message(TransactionStates.waiting_for_amount)
async def process_transaction_amount(message: Message, state: FSMContext, db: Database, user: dict):
    """Обработка суммы транзакции"""
    try:
        # Очищаем ввод
        amount_text = message.text.strip().replace(',', '.').replace(' ', '')

        # Убираем руб/рублей и т.д.
        amount_text = ''.join([c for c in amount_text if c.isdigit() or c in ['.', ',']])

        if not amount_text:
            await message.answer("❌ Пожалуйста, введите число")
            return

        amount = float(amount_text)

        if amount <= 0:
            await message.answer("❌ Сумма должна быть больше 0")
            return

        if amount > 1000000000:  # 1 миллиард
            await message.answer("❌ Сумма слишком большая")
            return

        await state.update_data(amount=amount)

        # Получаем категории пользователя
        categories = await db.get_categories(user.id)

        if not categories:
            await message.answer("❌ У вас нет категорий. Сначала создайте категории.")
            await state.clear()
            return

        await state.set_state(TransactionStates.waiting_for_category)

        # Создаем клавиатуру с категориями
        builder = InlineKeyboardBuilder()

        # Группируем категории по типам
        income_categories = [c for c in categories if c.category_type == 'income']
        expense_categories = [c for c in categories if c.category_type == 'expense']

        data = await state.get_data()
        transaction_type = data.get('transaction_type')

        if transaction_type == 'income':
            target_categories = income_categories if income_categories else categories
        else:
            target_categories = expense_categories if expense_categories else categories

        for category in target_categories[:15]:  # Ограничиваем 15 категориями
            builder.add(InlineKeyboardButton(
                text=category.name,
                callback_data=f"category_{category.id}"
            ))

        # Кнопка для создания новой категории
        builder.add(InlineKeyboardButton(
            text="➕ Новая категория",
            callback_data="new_category"
        ))

        builder.add(InlineKeyboardButton(
            text="📋 Без категории",
            callback_data="category_none"
        ))

        builder.adjust(2)

        type_text = "дохода" if transaction_type == "income" else "расхода"

        await message.answer(
            f"🏷️ *Категория {type_text}*\n\n"
            f"Сумма: *{amount:,.2f} руб.*\n\n"
            f"Выберите категорию:",
            reply_markup=builder.as_markup()
        )

    except ValueError:
        await message.answer("❌ Пожалуйста, введите корректное число")
    except Exception as e:
        logger.error(f"Error processing amount: {e}")
        await message.answer("❌ Произошла ошибка")


@router.callback_query(TransactionStates.waiting_for_category, F.data.startswith("category_"))
async def process_transaction_category(callback: CallbackQuery, state: FSMContext):
    """Обработка выбора категории"""
    try:
        category_data = callback.data.split("_")[1]

        if category_data == "none":
            category_id = None
            category_name = "Без категории"
        else:
            category_id = int(category_data)
            # Здесь нужно получить имя категории, но пока используем ID
            category_name = f"Категория #{category_id}"

        await state.update_data(category_id=category_id, category_name=category_name)
        await state.set_state(TransactionStates.waiting_for_description)

        data = await state.get_data()
        amount = data.get('amount', 0)
        transaction_type = data.get('transaction_type', 'expense')

        type_text = "доход" if transaction_type == "income" else "расход"

        builder = ReplyKeyboardBuilder()
        builder.add(KeyboardButton(text="💳 Без описания"))
        builder.adjust(1)

        await callback.message.answer(
            f"📝 *Описание {type_text}а*\n\n"
            f"*Сумма:* {amount:,.2f} руб.\n"
            f"*Категория:* {category_name}\n\n"
            f"Введите описание транзакции:\n\n"
            f"Примеры:\n"
            f"• 'Зарплата за январь'\n"
            f"• 'Продукты в Пятерочке'\n"
            f"• 'Оплата интернета'\n\n"
            f"Или нажмите '💳 Без описания'",
            reply_markup=builder.as_markup(resize_keyboard=True)
        )

        await callback.answer()

    except Exception as e:
        logger.error(f"Error processing category: {e}")
        await callback.message.answer("❌ Произошла ошибка")
        await callback.answer()


@router.message(TransactionStates.waiting_for_description)
async def process_transaction_description(message: Message, state: FSMContext, db: Database, user: dict):
    """Обработка описания и сохранение транзакции"""
    try:
        description = message.text.strip()

        if description == "💳 Без описания":
            description = ""

        data = await state.get_data()

        # Проверяем обязательные поля
        required_fields = ['amount', 'transaction_type']
        for field in required_fields:
            if field not in data:
                await message.answer("❌ Ошибка: не все данные заполнены")
                await state.clear()
                return

        # Создаем транзакцию
        transaction = await db.create_transaction(
            user_id=user.id,
            amount=data['amount'],
            description=description if description else None,
            category_id=data.get('category_id'),
            transaction_type=data['transaction_type']
        )

        # Получаем название категории
        category_name = data.get('category_name', 'Без категории')

        type_text = "доход" if data['transaction_type'] == "income" else "расход"
        type_emoji = "💰" if data['transaction_type'] == "income" else "💳"

        await message.answer(
            f"{type_emoji} *Транзакция добавлена!*\n\n"
            f"*Тип:* {type_text}\n"
            f"*Сумма:* {data['amount']:,.2f} руб.\n"
            f"*Категория:* {category_name}\n"
            f"*Описание:* {description if description else 'Нет'}\n"
            f"*Дата:* {transaction.date.strftime('%d.%m.%Y %H:%M')}\n\n"
            f"💡 Транзакция сохранена в вашей истории.",
            reply_markup=None  # Убираем клавиатуру
        )

        # Показываем обновленный баланс
        summary = await db.get_transaction_summary(user.id, "month")

        await message.answer(
            f"📊 *Ваш баланс за месяц:*\n\n"
            f"💰 *Доходы:* {summary['total_income']:,.2f} руб.\n"
            f"💳 *Расходы:* {summary['total_expense']:,.2f} руб.\n"
            f"📈 *Баланс:* {summary['balance']:,.2f} руб."
        )

        await state.clear()

    except Exception as e:
        logger.error(f"Error saving transaction: {e}")
        await message.answer("❌ Произошла ошибка при сохранении транзакции")
        await state.clear()


@router.callback_query(F.data == "new_category")
async def create_new_category(callback: CallbackQuery, state: FSMContext, db: Database, user: dict):
    """Создание новой категории"""
    try:
        data = await state.get_data()
        transaction_type = data.get('transaction_type', 'expense')

        # Здесь должна быть логика создания новой категории
        # Пока просто возвращаем к выбору категории

        categories = await db.get_categories(user.id)

        builder = InlineKeyboardBuilder()

        if transaction_type == 'income':
            target_categories = [c for c in categories if c.category_type == 'income']
        else:
            target_categories = [c for c in categories if c.category_type == 'expense']

        for category in target_categories[:15]:
            builder.add(InlineKeyboardButton(
                text=category.name,
                callback_data=f"category_{category.id}"
            ))

        builder.add(InlineKeyboardButton(
            text="📋 Без категории",
            callback_data="category_none"
        ))

        builder.adjust(2)

        await callback.message.answer(
            "⚠️ *Создание категорий временно недоступно*\n\n"
            "Выберите из существующих категорий:",
            reply_markup=builder.as_markup()
        )

        await callback.answer()

    except Exception as e:
        logger.error(f"Error creating category: {e}")
        await callback.message.answer("❌ Произошла ошибка")
        await callback.answer()


@router.message(TransactionStates.waiting_for_type, F.text == "🔙 Назад")
async def cancel_transaction(message: Message, state: FSMContext):
    """Отмена добавления транзакции"""
    await state.clear()
    await message.answer(
        "❌ Добавление транзакции отменено.",
        reply_markup=None
    )


@router.message(Command("quick_add"))
async def cmd_quick_add(message: Message, db: Database, user: dict):
    """Быстрое добавление расхода"""
    try:
        # Пытаемся разобрать сообщение типа "500 продукты"
        parts = message.text.split(maxsplit=2)

        if len(parts) < 2:
            await message.answer(
                "💳 *Быстрое добавление расхода*\n\n"
                "Формат: /quick_add [сумма] [описание]\n\n"
                "Примеры:\n"
                "/quick_add 500 кофе\n"
                "/quick_add 1500 продукты\n"
                "/quick_add 250 обед"
            )
            return

        try:
            amount = float(parts[1].replace(',', '.'))
            description = parts[2] if len(parts) > 2 else "Быстрый расход"
        except (ValueError, IndexError):
            await message.answer("❌ Неправильный формат. Пример: /quick_add 500 продукты")
            return

        # Создаем транзакцию с категорией по умолчанию
        transaction = await db.create_transaction(
            user_id=user.id,
            amount=amount,
            description=description,
            category_id=None,  # Без категории
            transaction_type="expense"
        )

        await message.answer(
            f"💳 *Расход добавлен!*\n\n"
            f"*Сумма:* {amount:,.2f} руб.\n"
            f"*Описание:* {description}\n"
            f"*Дата:* {transaction.date.strftime('%d.%m.%Y %H:%M')}"
        )

    except Exception as e:
        logger.error(f"Error in quick add: {e}")
        await message.answer("❌ Произошла ошибка")