"""
Обработчики для управления категориями
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from database.db import Database
from bot.core.states import TransactionStates
from utils.validators import validate_category
import logging

logger = logging.getLogger(__name__)
router = Router()


@router.message(Command("categories"))
@router.message(F.text == "📂 Категории")
async def cmd_categories(message: Message, db: Database, user: dict):
    """Показать категории пользователя"""
    categories = await db.get_user_categories(user.id)

    if not categories:
        await message.answer(
            "📭 *У вас еще нет категорий*\n\n"
            "Создайте первую категорию или используйте стандартные."
        )
        return

    # Разделяем категории по типам
    expense_categories = [c for c in categories if c.category_type in ['expense', 'both']]
    income_categories = [c for c in categories if c.category_type in ['income', 'both']]

    text = "📂 *Ваши категории:*\n\n"

    if expense_categories:
        text += "💸 *Расходы:*\n"
        for cat in expense_categories:
            emoji = cat.emoji or "📁"
            text += f"{emoji} {cat.name}"
            if cat.budget_limit > 0:
                text += f" (лимит: {cat.budget_limit:,.2f} ₽)"
            text += "\n"
        text += "\n"

    if income_categories:
        text += "💵 *Доходы:*\n"
        for cat in income_categories:
            emoji = cat.emoji or "📁"
            text += f"{emoji} {cat.name}\n"

    await message.answer(text)


@router.callback_query(F.data == "create_category")
async def create_category_start(callback: CallbackQuery, state: FSMContext):
    """Начать создание категории"""
    await state.set_state(TransactionStates.waiting_for_type)

    await callback.message.edit_text(
        "📂 *Создание новой категории*\n\n"
        "Выберите тип категории:",
        reply_markup=get_type_keyboard()
    )

    await callback.answer()


@router.callback_query(F.data.startswith("type_"))
async def process_category_type(callback: CallbackQuery, state: FSMContext):
    """Обработка типа категории"""
    category_type = callback.data.replace("type_", "")

    await state.update_data(category_type=category_type)
    await state.set_state(TransactionStates.waiting_for_category)

    type_text = "доходов" if category_type == "income" else "расходов"

    await callback.message.edit_text(
        f"✏️ *Создание категории {type_text}*\n\n"
        "Введите название новой категории:"
    )

    await callback.answer()


@router.message(TransactionStates.waiting_for_category)
async def process_new_category_name(message: Message, state: FSMContext, db: Database, user: dict):
    """Обработка названия новой категории"""
    category_name = message.text.strip()

    # Валидируем название
    is_valid, valid_name, error = validate_category(category_name)

    if not is_valid:
        await message.answer(f"❌ {error}\nПопробуйте еще раз:")
        return

    # Получаем тип категории
    data = await state.get_data()
    category_type = data.get('category_type', 'expense')

    try:
        # Создаем категорию
        category = await db.add_category(
            user_id=user.id,
            name=valid_name,
            category_type=category_type,
            emoji="📁"  # Можно добавить выбор эмодзи
        )

        type_text = "доходов" if category_type == "income" else "расходов"

        await message.answer(
            f"✅ *Категория создана!*\n\n"
            f"*Название:* {valid_name}\n"
            f"*Тип:* {type_text}\n"
            f"*Эмодзи:* 📁\n\n"
            f"Теперь вы можете использовать эту категорию для транзакций."
        )

        await state.clear()

    except Exception as e:
        logger.error(f"Error creating category: {e}")
        await message.answer("❌ Произошла ошибка при создании категории")
        await state.clear()