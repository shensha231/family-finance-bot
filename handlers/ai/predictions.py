"""
AI предсказания и прогнозы
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from services.ai_service import DeepSeekAIService
from database.db import Database
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)
router = Router()

# FSM для прогнозов
class PredictionStates(StatesGroup):
    waiting_for_period = State()


@router.message(Command("predict"))
@router.message(F.text == "🔮 Прогноз")
async def cmd_predict(message: Message, state: FSMContext):
    """Начать прогнозирование"""
    await state.set_state(PredictionStates.waiting_for_period)

    await message.answer(
        "🔮 *AI Финансовые прогнозы*\n\n"
        "На какой период сделать прогноз?\n\n"
        "📅 *На месяц вперед*\n"
        "📊 *На 3 месяца*\n"
        "🎯 *На 6 месяцев*\n"
        "📈 *На год*"
    )


@router.message(PredictionStates.waiting_for_period)
async def process_prediction_period(message: Message, state: FSMContext, db: Database, user: dict):
    """Обработка периода прогноза"""
    try:
        ai_service = DeepSeekAIService()

        if not ai_service.enabled:
            await message.answer("❌ AI сервис не настроен")
            await state.clear()
            return

        period_map = {
            "на месяц": "month",
            "месяц": "month",
            "1 месяц": "month",
            "на 3 месяца": "3months",
            "3 месяца": "3months",
            "на 6 месяцев": "6months",
            "6 месяцев": "6months",
            "на год": "year",
            "год": "year"
        }

        text = message.text.lower()
        period = None

        for key, value in period_map.items():
            if key in text:
                period = value
                break

        if not period:
            await message.answer("❌ Пожалуйста, выберите период из предложенных")
            return

        await message.answer("🤖 *Анализирую данные и строю прогноз...*")

        # Получаем исторические данные
        transactions = await db.get_user_transactions(
            user.id,
            "year",  # Берем данные за год для анализа
            limit=100
        )

        if len(transactions) < 10:
            await message.answer(
                "❌ Недостаточно данных для прогноза.\n"
                "Нужно минимум 10 транзакций."
            )
            await state.clear()
            return

        # Подготавливаем данные для AI
        transaction_data = []
        for t in transactions:
            transaction_data.append({
                'date': t.date.strftime("%Y-%m-%d"),
                'amount': float(t.amount),
                'type': t.transaction_type,
                'category': t.category.name if t.category else 'Без категории'
            })

        # Получаем прогноз
        prediction = await ai_service.predict_future_spending(
            transaction_data=transaction_data,
            period=period
        )

        # Получаем текущие данные для сравнения
        current_summary = await db.get_transaction_summary(user.id, "month")

        await message.answer(
            f"🔮 *AI Прогноз на {period.replace('months', ' месяцев').replace('month', 'месяц').replace('year', 'год')}:*\n\n"
            f"📊 *Текущие показатели (месяц):*\n"
            f"• Доходы: {current_summary['total_income']:,.2f} руб.\n"
            f"• Расходы: {current_summary['total_expense']:,.2f} руб.\n"
            f"• Баланс: {current_summary['balance']:,.2f} руб.\n\n"
            f"{prediction}\n\n"
            f"📌 *Рекомендации:*\n"
            f"• Регулярно отслеживайте расходы\n"
            f"• Корректируйте бюджет по мере необходимости\n"
            f"• Создавайте финансовые цели"
        )

        await state.clear()

    except Exception as e:
        logger.error(f"Error in AI prediction: {e}")
        await message.answer("❌ Произошла ошибка при построении прогноза")
        await state.clear()


@router.message(F.text == "📈 Тренды")
async def cmd_trends(message: Message, db: Database, user: dict):
    """Показать финансовые тренды"""
    try:
        ai_service = DeepSeekAIService()

        if not ai_service.enabled:
            await message.answer("❌ AI сервис не настроен")
            return

        # Получаем данные за последние 6 месяцев
        end_date = datetime.now()
        start_date = end_date - timedelta(days=180)

        transactions = await db.get_transactions_by_date_range(
            user_id=user.id,
            start_date=start_date,
            end_date=end_date
        )

        if len(transactions) < 20:
            await message.answer(
                "❌ Недостаточно данных для анализа трендов.\n"
                "Нужно минимум 20 транзакций за 6 месяцев."
            )
            return

        # Группируем по месяцам
        monthly_data = {}
        for t in transactions:
            month_key = t.date.strftime("%Y-%m")
            if month_key not in monthly_data:
                monthly_data[month_key] = {'income': 0, 'expense': 0}

            if t.transaction_type == 'income':
                monthly_data[month_key]['income'] += t.amount
            else:
                monthly_data[month_key]['expense'] += t.amount

        await message.answer("🤖 *Анализирую финансовые тренды...*")

        trends = await ai_service.analyze_financial_trends(monthly_data)

        await message.answer(
            f"📈 *AI Анализ финансовых трендов:*\n\n"
            f"*Период:* 6 месяцев\n"
            f"*Всего транзакций:* {len(transactions)}\n\n"
            f"{trends}"
        )

    except Exception as e:
        logger.error(f"Error in trends analysis: {e}")
        await message.answer("❌ Произошла ошибка при анализе трендов")


@router.message(F.text == "⚠️ Риски")
async def cmd_risks(message: Message, db: Database, user: dict):
    """Анализ финансовых рисков"""
    try:
        ai_service = DeepSeekAIService()

        if not ai_service.enabled:
            await message.answer("❌ AI сервис не настроен")
            return

        # Получаем данные пользователя
        summary = await db.get_transaction_summary(user.id, "month")
        goals = await db.get_user_goals(user.id, include_completed=False)
        recurring = await db.get_recurring_transactions(user.id)

        user_data = {
            'monthly_income': summary['total_income'],
            'monthly_expenses': summary['total_expense'],
            'current_balance': summary['balance'],
            'active_goals': len(goals),
            'recurring_payments': len(recurring),
            'emergency_fund': 0  # Можно добавить поле в модель User
        }

        await message.answer("🤖 *Анализирую финансовые риски...*")

        risk_analysis = await ai_service.analyze_financial_risks(user_data)

        await message.answer(
            f"⚠️ *AI Анализ финансовых рисков:*\n\n"
            f"*Текущая ситуация:*\n"
            f"• Месячный доход: {summary['total_income']:,.2f} руб.\n"
            f"• Месячные расходы: {summary['total_expense']:,.2f} руб.\n"
            f"• Баланс: {summary['balance']:,.2f} руб.\n"
            f"• Активные цели: {len(goals)}\n"
            f"• Регулярные платежи: {len(recurring)}\n\n"
            f"{risk_analysis}"
        )

    except Exception as e:
        logger.error(f"Error in risk analysis: {e}")
        await message.answer("❌ Произошла ошибка при анализе рисков")