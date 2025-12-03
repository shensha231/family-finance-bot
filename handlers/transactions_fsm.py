# handlers/transactions_fsm.py
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder
from database.db import Database
import logging
from datetime import datetime

from bot.core.states import IncomeStates, ExpenseStates

logger = logging.getLogger(__name__)
router = Router()


@router.message(IncomeStates.waiting_for_amount)
async def process_income_amount(message: Message, state: FSMContext):
    """Обработка суммы дохода"""
    try:
        # Очищаем ввод
        amount_text = message.text.strip().replace(',', '.').replace(' ', '')

        # Убираем все нецифровые символы кроме точки
        cleaned_text = ''
        for char in amount_text:
            if char.isdigit() or char == '.':
                cleaned_text += char

        if not cleaned_text:
            await message.answer("❌ Пожалуйста, введите число")
            return

        # Проверяем, что это число
        try:
            amount = float(cleaned_text)
        except ValueError:
            await message.answer("❌ Пожалуйста, введите корректное число")
            return

        if amount <= 0:
            await message.answer("❌ Сумма должна быть больше 0")
            return

        if amount > 1000000000:  # 1 миллиард
            await message.answer("❌ Сумма слишком большая")
            return

        # Сохраняем сумму
        await state.update_data(amount=amount)

        # Создаем клавиатуру с категориями по умолчанию
        builder = InlineKeyboardBuilder()

        # Стандартные категории доходов
        default_income_categories = [
            ("💰 Зарплата", "salary"),
            ("💼 Фриланс", "freelance"),
            ("📈 Инвестиции", "investments"),
            ("🎁 Подарок", "gift"),
            ("🏆 Премия", "bonus"),
            ("🔄 Возврат", "refund"),
            ("🏠 Аренда", "rent_income"),
            ("📚 Стипендия", "scholarship"),
            ("➕ Другое", "other_income")
        ]

        for text, data in default_income_categories:
            builder.add(InlineKeyboardButton(
                text=text,
                callback_data=f"income_category_{data}"
            ))

        builder.adjust(2)

        await message.answer(
            f"💰 *Сумма:* {amount:,.2f} руб.\n\n"
            "🏷️ *Шаг 2 из 3: Выберите категорию*\n\n"
            "Выберите категорию дохода:",
            reply_markup=builder.as_markup()
        )
        await state.set_state(IncomeStates.waiting_for_category)

    except Exception as e:
        logger.error(f"Error processing income amount: {e}", exc_info=True)
        await message.answer("❌ Произошла ошибка при обработке суммы. Попробуйте еще раз.")


@router.message(ExpenseStates.waiting_for_amount)
async def process_expense_amount(message: Message, state: FSMContext):
    """Обработка суммы расхода"""
    try:
        amount_text = message.text.strip().replace(',', '.').replace(' ', '')

        # Убираем все нецифровые символы кроме точки
        cleaned_text = ''
        for char in amount_text:
            if char.isdigit() or char == '.':
                cleaned_text += char

        if not cleaned_text:
            await message.answer("❌ Пожалуйста, введите число")
            return

        try:
            amount = float(cleaned_text)
        except ValueError:
            await message.answer("❌ Пожалуйста, введите корректное число")
            return

        if amount <= 0:
            await message.answer("❌ Сумма должна быть больше 0")
            return

        if amount > 1000000000:
            await message.answer("❌ Сумма слишком большая")
            return

        await state.update_data(amount=amount)

        # Стандартные категории расходов
        builder = InlineKeyboardBuilder()

        default_expense_categories = [
            ("🛒 Продукты", "food"),
            ("🚗 Транспорт", "transport"),
            ("🏠 Жилье", "housing"),
            ("💡 Коммуналка", "utilities"),
            ("👕 Одежда", "clothing"),
            ("🏥 Здоровье", "health"),
            ("🎬 Развлечения", "entertainment"),
            ("📚 Образование", "education"),
            ("🎁 Подарки", "gifts"),
            ("➕ Другое", "other_expense")
        ]

        for text, data in default_expense_categories:
            builder.add(InlineKeyboardButton(
                text=text,
                callback_data=f"expense_category_{data}"
            ))

        builder.adjust(2)

        await message.answer(
            f"💳 *Сумма:* {amount:,.2f} руб.\n\n"
            "🏷️ *Шаг 2 из 3: Выберите категорию*\n\n"
            "Выберите категорию расхода:",
            reply_markup=builder.as_markup()
        )
        await state.set_state(ExpenseStates.waiting_for_category)

    except Exception as e:
        logger.error(f"Error processing expense amount: {e}", exc_info=True)
        await message.answer("❌ Произошла ошибка при обработке суммы. Попробуйте еще раз.")


@router.callback_query(F.data.startswith("income_category_"))
async def process_income_category(callback: CallbackQuery, state: FSMContext):
    """Обработка выбора категории дохода"""
    try:
        category_data = callback.data.split("_")[2]

        await state.update_data(category=category_data)
        await state.set_state(IncomeStates.waiting_for_description)

        data = await state.get_data()
        amount = data.get('amount', 0)

        # Названия категорий
        category_names = {
            "salary": "Зарплата",
            "freelance": "Фриланс",
            "investments": "Инвестиции",
            "gift": "Подарок",
            "bonus": "Премия",
            "refund": "Возврат",
            "rent_income": "Аренда",
            "scholarship": "Стипендия",
            "other_income": "Другое"
        }

        category_name = category_names.get(category_data, "Доход")

        await callback.message.answer(
            f"💰 *Сумма:* {amount:,.2f} руб.\n"
            f"🏷️ *Категория:* {category_name}\n\n"
            "📝 *Шаг 3 из 3: Введите описание*\n\n"
            "Введите описание дохода:\n"
            "Примеры: Зарплата за январь, Фриланс проект, Дивиденды\n\n"
            "Или отправьте 'Пропустить' для сохранения без описания"
        )

        await callback.answer()

    except Exception as e:
        logger.error(f"Error processing income category: {e}", exc_info=True)
        await callback.message.answer("❌ Произошла ошибка при выборе категории")
        await callback.answer()


@router.callback_query(F.data.startswith("expense_category_"))
async def process_expense_category(callback: CallbackQuery, state: FSMContext):
    """Обработка выбора категории расхода"""
    try:
        category_data = callback.data.split("_")[2]

        await state.update_data(category=category_data)
        await state.set_state(ExpenseStates.waiting_for_description)

        data = await state.get_data()
        amount = data.get('amount', 0)

        # Названия категорий
        category_names = {
            "food": "Продукты",
            "transport": "Транспорт",
            "housing": "Жилье",
            "utilities": "Коммуналка",
            "clothing": "Одежда",
            "health": "Здоровье",
            "entertainment": "Развлечения",
            "education": "Образование",
            "gifts": "Подарки",
            "other_expense": "Другое"
        }

        category_name = category_names.get(category_data, "Расход")

        await callback.message.answer(
            f"💳 *Сумма:* {amount:,.2f} руб.\n"
            f"🏷️ *Категория:* {category_name}\n\n"
            "📝 *Шаг 3 из 3: Введите описание*\n\n"
            "Введите описание расхода:\n"
            "Примеры: Продукты в Пятерочке, Бензин, Кино\n\n"
            "Или отправьте 'Пропустить' для сохранения без описания"
        )

        await callback.answer()

    except Exception as e:
        logger.error(f"Error processing expense category: {e}", exc_info=True)
        await callback.message.answer("❌ Произошла ошибка при выборе категории")
        await callback.answer()


@router.message(IncomeStates.waiting_for_description)
async def process_income_description(message: Message, state: FSMContext, db: Database):
    """Обработка описания и сохранение дохода"""
    try:
        description = message.text.strip()

        if description.lower() in ['пропустить', 'skip', 'нет', 'без описания']:
            description = None

        data = await state.get_data()
        amount = data.get('amount')
        category_data = data.get('category', 'other_income')

        if not amount:
            await message.answer("❌ Ошибка: сумма не найдена. Начните заново.")
            await state.clear()
            return

        # Названия категорий
        category_names = {
            "salary": "Зарплата",
            "freelance": "Фриланс",
            "investments": "Инвестиции",
            "gift": "Подарок",
            "bonus": "Премия",
            "refund": "Возврат",
            "rent_income": "Аренда",
            "scholarship": "Стипендия",
            "other_income": "Другое"
        }

        category_name = category_names.get(category_data, "Доход")

        # Сохраняем в БД через middleware
        try:
            # Создаем транзакцию
            transaction = await db.create_transaction(
                user_id=message.from_user.id,
                amount=amount,
                description=description,
                category_name=category_name,  # Используем имя категории
                transaction_type='income'
            )

            await message.answer(
                f"✅ *Доход добавлен!*\n\n"
                f"💰 *Сумма:* {amount:,.2f} руб.\n"
                f"🏷️ *Категория:* {category_name}\n"
                f"📝 *Описание:* {description if description else 'Нет'}\n"
                f"📅 *Дата:* {datetime.now().strftime('%d.%m.%Y %H:%M')}\n\n"
                f"💡 Транзакция сохранена."
            )

        except Exception as db_error:
            logger.error(f"Database error: {db_error}")
            await message.answer(
                f"⚠️ *Доход добавлен (без сохранения в БД)*\n\n"
                f"💰 *Сумма:* {amount:,.2f} руб.\n"
                f"🏷️ *Категория:* {category_name}\n"
                f"📝 *Описание:* {description if description else 'Нет'}\n\n"
                f"❌ Ошибка базы данных. Данные не сохранены."
            )

        # Возвращаем в главное меню
        from bot.keyboards.main import get_main_keyboard
        await message.answer(
            "↩️ Возвращаемся в главное меню",
            reply_markup=get_main_keyboard()
        )

        await state.clear()

    except Exception as e:
        logger.error(f"Error saving income: {e}", exc_info=True)
        await message.answer("❌ Произошла ошибка при сохранении. Попробуйте еще раз.")
        await state.clear()


@router.message(ExpenseStates.waiting_for_description)
async def process_expense_description(message: Message, state: FSMContext, db: Database):
    """Обработка описания и сохранение расхода"""
    try:
        description = message.text.strip()

        if description.lower() in ['пропустить', 'skip', 'нет', 'без описания']:
            description = None

        data = await state.get_data()
        amount = data.get('amount')
        category_data = data.get('category', 'other_expense')

        if not amount:
            await message.answer("❌ Ошибка: сумма не найдена. Начните заново.")
            await state.clear()
            return

        # Названия категорий
        category_names = {
            "food": "Продукты",
            "transport": "Транспорт",
            "housing": "Жилье",
            "utilities": "Коммуналка",
            "clothing": "Одежда",
            "health": "Здоровье",
            "entertainment": "Развлечения",
            "education": "Образование",
            "gifts": "Подарки",
            "other_expense": "Другое"
        }

        category_name = category_names.get(category_data, "Расход")

        # Сохраняем в БД через middleware
        try:
            # Создаем транзакцию
            transaction = await db.create_transaction(
                user_id=message.from_user.id,
                amount=amount,
                description=description,
                category_name=category_name,  # Используем имя категории
                transaction_type='expense'
            )

            await message.answer(
                f"✅ *Расход добавлен!*\n\n"
                f"💳 *Сумма:* {amount:,.2f} руб.\n"
                f"🏷️ *Категория:* {category_name}\n"
                f"📝 *Описание:* {description if description else 'Нет'}\n"
                f"📅 *Дата:* {datetime.now().strftime('%d.%m.%Y %H:%M')}\n\n"
                f"💡 Транзакция сохранена."
            )

        except Exception as db_error:
            logger.error(f"Database error: {db_error}")
            await message.answer(
                f"⚠️ *Расход добавлен (без сохранения в БД)*\n\n"
                f"💳 *Сумма:* {amount:,.2f} руб.\n"
                f"🏷️ *Категория:* {category_name}\n"
                f"📝 *Описание:* {description if description else 'Нет'}\n\n"
                f"❌ Ошибка базы данных. Данные не сохранены."
            )

        # Возвращаем в главное меню
        from bot.keyboards.main import get_main_keyboard
        await message.answer(
            "↩️ Возвращаемся в главное меню",
            reply_markup=get_main_keyboard()
        )

        await state.clear()

    except Exception as e:
        logger.error(f"Error saving expense: {e}", exc_info=True)
        await message.answer("❌ Произошла ошибка при сохранении. Попробуйте еще раз.")
        await state.clear()