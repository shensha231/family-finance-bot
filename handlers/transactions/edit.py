"""
Обработчики для редактирования транзакций
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from bot.core.states import TransactionStates
from database.db import Database
from utils.validators import validate_amount, validate_date
from bot.keyboards.transactions import get_categories_keyboard
import logging

logger = logging.getLogger(__name__)
router = Router()


@router.callback_query(F.data.startswith("edit_"))
async def start_edit_transaction(callback: CallbackQuery, state: FSMContext, db: Database):
    """Начать редактирование транзакции"""
    try:
        transaction_id = int(callback.data.replace("edit_", ""))

        # Сохраняем ID транзакции
        await state.update_data(transaction_id=transaction_id, editing=True)

        await callback.message.edit_text(
            "✏️ *Редактирование транзакции*\n\n"
            "Что вы хотите изменить?\n"
            "1. Сумму\n"
            "2. Категорию\n"
            "3. Описание\n"
            "4. Дату\n\n"
            "Отправьте номер пункта (1-4):"
        )

        await callback.answer()

    except Exception as e:
        logger.error(f"Error starting edit: {e}")
        await callback.answer("❌ Произошла ошибка")


@router.message(F.text.in_(["1", "2", "3", "4"]))
async def process_edit_choice(message: Message, state: FSMContext):
    """Обработка выбора редактирования"""
    choice = message.text

    data = await state.get_data()

    if not data.get('editing'):
        return

    if choice == "1":
        await state.set_state(TransactionStates.waiting_for_amount)
        await message.answer("Введите новую сумму:")

    elif choice == "2":
        await state.set_state(TransactionStates.waiting_for_category)
        await message.answer(
            "Выберите новую категорию:",
            reply_markup=get_categories_keyboard()
        )

    elif choice == "3":
        await state.set_state(TransactionStates.waiting_for_description)
        await message.answer("Введите новое описание:")

    elif choice == "4":
        await state.set_state(TransactionStates.waiting_for_date)
        await message.answer("Введите новую дату:")

    await state.update_data(edit_choice=choice)


@router.message(TransactionStates.waiting_for_amount)
async def process_edit_amount(message: Message, state: FSMContext, db: Database):
    """Обработка новой суммы при редактировании"""
    data = await state.get_data()

    if not data.get('editing'):
        return

    # Валидируем сумму
    is_valid, amount, error = validate_amount(message.text)

    if not is_valid:
        await message.answer(f"❌ {error}\nПопробуйте еще раз:")
        return

    # Обновляем транзакцию
    transaction_id = data['transaction_id']
    success = await db.update_transaction(transaction_id, amount=amount)

    if success:
        await message.answer(f"✅ Сумма обновлена: {amount}")
    else:
        await message.answer("❌ Не удалось обновить сумму")

    await state.clear()


@router.callback_query(F.data.startswith("category_"))
async def process_edit_category(callback: CallbackQuery, state: FSMContext, db: Database):
    """Обработка новой категории при редактировании"""
    data = await state.get_data()

    if not data.get('editing'):
        await callback.answer()
        return

    try:
        # Парсим ID категории
        parts = callback.data.split("_")
        if len(parts) >= 3:
            category_id = int(parts[2])

            # Обновляем транзакцию
            transaction_id = data['transaction_id']
            success = await db.update_transaction(transaction_id, category_id=category_id)

            if success:
                await callback.message.edit_text("✅ Категория обновлена")
            else:
                await callback.message.edit_text("❌ Не удалось обновить категорию")

        await state.clear()

    except Exception as e:
        logger.error(f"Error editing category: {e}")
        await callback.message.edit_text("❌ Произошла ошибка")

    await callback.answer()


@router.message(TransactionStates.waiting_for_description)
async def process_edit_description(message: Message, state: FSMContext, db: Database):
    """Обработка нового описания при редактировании"""
    data = await state.get_data()

    if not data.get('editing'):
        return

    description = message.text.strip()

    # Обновляем транзакцию
    transaction_id = data['transaction_id']
    success = await db.update_transaction(transaction_id, description=description)

    if success:
        await message.answer(f"✅ Описание обновлено: {description}")
    else:
        await message.answer("❌ Не удалось обновить описание")

    await state.clear()


@router.message(TransactionStates.waiting_for_date)
async def process_edit_date(message: Message, state: FSMContext, db: Database):
    """Обработка новой даты при редактировании"""
    data = await state.get_data()

    if not data.get('editing'):
        return

    date_str = message.text.strip()

    # Валидируем дату
    is_valid, new_date, error = validate_date(date_str)

    if not is_valid:
        await message.answer(f"❌ {error}\nПопробуйте еще раз:")
        return

    # Обновляем транзакцию
    transaction_id = data['transaction_id']
    success = await db.update_transaction(transaction_id, date=new_date)

    if success:
        from utils.formatters import format_date
        await message.answer(f"✅ Дата обновлена: {format_date(new_date)}")
    else:
        await message.answer("❌ Не удалось обновить дату")

    await state.clear()