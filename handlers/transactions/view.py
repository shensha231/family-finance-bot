"""
Обработчики для просмотра транзакций
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from database.db import Database
from bot.keyboards.transactions import get_period_keyboard, get_transaction_actions_keyboard
from utils.formatters import format_amount, format_date
import logging

logger = logging.getLogger(__name__)
router = Router()


@router.message(Command("transactions"))
@router.message(F.text == "📋 История операций")
async def cmd_view_transactions(message: Message, state: FSMContext):
    """Показать историю транзакций"""
    await message.answer(
        "📅 *Выберите период для просмотра:*",
        reply_markup=get_period_keyboard()
    )


@router.callback_query(F.data.startswith("period_"))
async def show_transactions_period(callback: CallbackQuery, db: Database, user: dict):
    """Показать транзакции за выбранный период"""
    try:
        period = callback.data.replace("period_", "")

        # Получаем транзакции
        transactions = await db.get_user_transactions(user.id, period, limit=10)

        if not transactions:
            await callback.message.edit_text(
                f"📭 *Нет транзакций за {period}*\n\n"
                "Добавьте первую транзакцию через меню 💰 Транзакции"
            )
            await callback.answer()
            return

        # Формируем список транзакций
        transactions_text = f"📋 *Транзакции за {period}:*\n\n"

        for i, t in enumerate(transactions, 1):
            emoji = "💵" if t.transaction_type == "income" else "💸"
            category_name = t.category.name if t.category else "Без категории"

            transactions_text += f"{i}. {emoji} *{format_amount(t.amount)}*\n"
            transactions_text += f"   📝 {t.description[:30] if t.description else 'Без описания'}\n"
            transactions_text += f"   📂 {category_name}\n"
            transactions_text += f"   📅 {format_date(t.date)}\n\n"

        # Добавляем сводку
        summary = await db.get_transaction_summary(user.id, period)

        summary_text = f"""
📊 *Сводка за {period}:*
💵 Доходы: {format_amount(summary['total_income'])}
💸 Расходы: {format_amount(summary['total_expense'])}
💰 Баланс: {format_amount(summary['balance'])}
📈 Сбережения: {summary['savings_rate']:.1f}%
"""

        full_text = transactions_text + summary_text

        if len(full_text) > 4000:
            # Если текст слишком длинный, отправляем частями
            await callback.message.edit_text(full_text[:4000])
            await callback.message.answer(full_text[4000:8000] if len(full_text) > 8000 else full_text[4000:])
        else:
            await callback.message.edit_text(full_text)

        await callback.answer(f"Показано {len(transactions)} транзакций")

    except Exception as e:
        logger.error(f"Error showing transactions: {e}")
        await callback.message.edit_text("❌ Произошла ошибка при загрузке транзакций")
        await callback.answer()


@router.callback_query(F.data.startswith("details_"))
async def show_transaction_details(callback: CallbackQuery, db: Database):
    """Показать детали транзакции"""
    try:
        transaction_id = int(callback.data.replace("details_", ""))

        # Получаем транзакцию
        from sqlalchemy import select
        from database.models import Transaction

        async with db.async_session() as session:
            result = await session.execute(
                select(Transaction).where(Transaction.id == transaction_id)
            )
            transaction = result.scalar_one_or_none()

            if not transaction:
                await callback.answer("❌ Транзакция не найдена")
                return

            # Форматируем детали
            emoji = "💵" if transaction.transaction_type == "income" else "💸"
            category_name = transaction.category.name if transaction.category else "Без категории"

            details_text = f"""
{emoji} *Детали транзакции*

*ID:* #{transaction.id}
*Сумма:* {format_amount(transaction.amount, transaction.currency)}
*Тип:* {'Доход' if transaction.transaction_type == 'income' else 'Расход'}
*Категория:* {category_name}
*Дата:* {format_date(transaction.date, include_time=True)}
*Создано:* {format_date(transaction.created_at, include_time=True)}
"""

            if transaction.description:
                details_text += f"*Описание:* {transaction.description}\n"

            if transaction.tags:
                details_text += f"*Теги:* {', '.join(transaction.tags)}\n"

            if transaction.is_recurring:
                details_text += f"*Регулярная:* Да ({transaction.recurring_frequency})\n"

            await callback.message.edit_text(
                details_text,
                reply_markup=get_transaction_actions_keyboard(transaction_id)
            )

        await callback.answer()

    except Exception as e:
        logger.error(f"Error showing transaction details: {e}")
        await callback.answer("❌ Произошла ошибка")


@router.callback_query(F.data.startswith("delete_"))
async def delete_transaction(callback: CallbackQuery, db: Database):
    """Удалить транзакцию"""
    try:
        transaction_id = int(callback.data.replace("delete_", ""))

        # Удаляем транзакцию
        success = await db.delete_transaction(transaction_id)

        if success:
            await callback.message.edit_text("✅ Транзакция успешно удалена")
            logger.info(f"Deleted transaction {transaction_id}")
        else:
            await callback.message.edit_text("❌ Транзакция не найдена")

        await callback.answer()

    except Exception as e:
        logger.error(f"Error deleting transaction: {e}")
        await callback.message.edit_text("❌ Произошла ошибка при удалении")
        await callback.answer()