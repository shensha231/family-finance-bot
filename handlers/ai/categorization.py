"""
AI категоризация транзакций
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from services.ai_service import DeepSeekAIService
from database.db import Database
import logging

logger = logging.getLogger(__name__)
router = Router()

# FSM для категоризации
class CategorizationStates(StatesGroup):
    waiting_for_transaction = State()
    waiting_for_category = State()


@router.message(Command("categorize"))
@router.message(F.text == "🏷️ Категоризировать")
async def cmd_categorize(message: Message, state: FSMContext):
    """Начать AI категоризацию"""
    await state.set_state(CategorizationStates.waiting_for_transaction)

    await message.answer(
        "🏷️ *AI Категоризация транзакций*\n\n"
        "Отправьте описание транзакции, и AI определит категорию:\n\n"
        "Примеры:\n"
        "• 'Купил продукты в Пятерочке'\n"
        "• 'Оплата интернета Ростелеком'\n"
        "• 'Билеты в кино на выходные'\n\n"
        "Введите описание:"
    )


@router.message(CategorizationStates.waiting_for_transaction)
async def process_transaction_description(message: Message, state: FSMContext, db: Database, user: dict):
    """Обработка описания транзакции"""
    try:
        ai_service = DeepSeekAIService()

        if not ai_service.enabled:
            await message.answer("❌ AI сервис не настроен")
            await state.clear()
            return

        description = message.text.strip()

        await message.answer("🤖 *Анализирую описание...*")

        # Получаем список доступных категорий
        categories = await db.get_categories(user.id)
        category_names = [cat.name for cat in categories]

        # Определяем категорию через AI
        suggested_category = await ai_service.categorize_transaction(
            description=description,
            available_categories=category_names
        )

        await state.update_data(
            description=description,
            suggested_category=suggested_category
        )
        await state.set_state(CategorizationStates.waiting_for_category)

        await message.answer(
            f"📊 *AI рекомендует категорию:*\n\n"
            f"*Описание:* {description}\n"
            f"*Категория:* {suggested_category}\n\n"
            f"✅ *Подтвердить*\n"
            f"🔄 *Выбрать другую*\n"
            f"❌ *Отмена*"
        )

    except Exception as e:
        logger.error(f"Error in AI categorization: {e}")
        await message.answer("❌ Произошла ошибка при категоризации")
        await state.clear()


@router.callback_query(CategorizationStates.waiting_for_category, F.data == "confirm_category")
async def confirm_category(callback: CallbackQuery, state: FSMContext, db: Database, user: dict):
    """Подтверждение категории"""
    try:
        data = await state.get_data()
        description = data.get('description')
        category_name = data.get('suggested_category')

        # Получаем ID категории
        categories = await db.get_categories(user.id)
        category = next((cat for cat in categories if cat.name == category_name), None)

        if not category:
            await callback.message.answer(f"❌ Категория '{category_name}' не найдена")
            await state.clear()
            return

        # Создаем транзакцию
        transaction = await db.create_transaction(
            user_id=user.id,
            amount=0,  # AI не определяет сумму
            description=description,
            category_id=category.id,
            transaction_type="expense"
        )

        await callback.message.answer(
            f"✅ *Транзакция сохранена!*\n\n"
            f"*Описание:* {description}\n"
            f"*Категория:* {category_name}\n"
            f"*Дата:* {transaction.date.strftime('%d.%m.%Y %H:%M')}"
        )

        await state.clear()

    except Exception as e:
        logger.error(f"Error confirming category: {e}")
        await callback.message.answer("❌ Произошла ошибка при сохранении")
        await state.clear()
    finally:
        await callback.answer()


@router.callback_query(CategorizationStates.waiting_for_category, F.data == "change_category")
async def change_category(callback: CallbackQuery, state: FSMContext, db: Database, user: dict):
    """Выбор другой категории"""
    try:
        categories = await db.get_categories(user.id)

        if not categories:
            await callback.message.answer("❌ Нет доступных категорий")
            await state.clear()
            return

        from aiogram.utils.keyboard import InlineKeyboardBuilder
        from aiogram.types import InlineKeyboardButton

        builder = InlineKeyboardBuilder()

        for category in categories:
            builder.add(InlineKeyboardButton(
                text=category.name,
                callback_data=f"select_category_{category.id}"
            ))

        builder.adjust(2)

        await callback.message.answer(
            "📋 *Выберите категорию:*",
            reply_markup=builder.as_markup()
        )

    except Exception as e:
        logger.error(f"Error changing category: {e}")
        await callback.message.answer("❌ Произошла ошибка")
        await state.clear()
    finally:
        await callback.answer()