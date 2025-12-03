"""
Обработчики для статистики
"""
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from database.db import Database
from services.analytics import AnalyticsService
from utils.formatters import format_amount, format_percentage
import logging

logger = logging.getLogger(__name__)
router = Router()


@router.message(F.text == "📊 Статистика")
async def cmd_statistics(message: Message, db: Database, user: dict):
    """Показать статистику"""
    try:
        analytics = AnalyticsService(db)

        # Получаем тренды
        trends = await analytics.get_spending_trends(user.id, months=6)

        if not trends['trends']:
            await message.answer(
                "📭 *Недостаточно данных для статистики*\n\n"
                "Добавьте транзакции за несколько месяцев."
            )
            return

        stats_text = f"""
📊 *Статистика за последние {len(trends['trends'])} месяцев*

📈 *Средние показатели:*
💵 Средний доход: {format_amount(trends['average_income'])}
💸 Средний расход: {format_amount(trends['average_expense'])}
📈 Средняя норма сбережений: {format_percentage(trends['average_savings_rate'])}

📉 *Изменения за месяц:*
"""

        if trends['income_change'] != 0:
            change_emoji = "📈" if trends['income_change'] > 0 else "📉"
            stats_text += f"{change_emoji} Доходы: {trends['income_change']:+.1f}%\n"

        if trends['expense_change'] != 0:
            change_emoji = "📈" if trends['expense_change'] > 0 else "📉"
            stats_text += f"{change_emoji} Расходы: {trends['expense_change']:+.1f}%\n"

        stats_text += "\n📅 *Помесячная статистика:*\n"

        for trend in trends['trends'][:3]:  # Показываем последние 3 месяца
            month_name = trend['month']
            savings_rate = trend['savings_rate']

            savings_emoji = "✅" if savings_rate > 20 else "⚠️" if savings_rate > 0 else "❌"

            stats_text += (
                f"{month_name}: "
                f"Доход {format_amount(trend['income'])}, "
                f"Расход {format_amount(trend['expense'])}, "
                f"Сбережения {savings_emoji} {savings_rate:.1f}%\n"
            )

        await message.answer(stats_text)

    except Exception as e:
        logger.error(f"Error showing statistics: {e}")
        await message.answer("❌ Произошла ошибка при загрузке статистики")


@router.message(F.text == "🔮 Прогноз")
async def cmd_forecast(message: Message, db: Database, user: dict):
    """Показать прогноз"""
    try:
        forecast = await db.get_financial_forecast(user.id, months=3)

        if not forecast['forecast']:
            await message.answer(
                "🔮 *Недостаточно данных для прогноза*\n\n"
                "Добавьте транзакции за несколько месяцев."
            )
            return

        forecast_text = f"""
🔮 *Финансовый прогноз на {len(forecast['forecast'])} месяца*

📊 *На основе средних показателей:*
💵 Средний доход: {format_amount(forecast['average_income'])}
💸 Средний расход: {format_amount(forecast['average_expense'])}
💰 Средние сбережения: {format_amount(forecast['average_income'] - forecast['average_expense'])}
"""

        forecast_text += "\n📅 *Прогноз по месяцам:*\n"

        for month in forecast['forecast']:
            savings = month['predicted_savings']
            savings_emoji = "✅" if savings > 0 else "⚠️" if savings == 0 else "❌"

            forecast_text += (
                f"{month['month']}: "
                f"Доход ~{format_amount(month['predicted_income'])}, "
                f"Расход ~{format_amount(month['predicted_expense'])}, "
                f"Сбережения {savings_emoji} ~{format_amount(savings)}\n"
            )

        if forecast['recommendations']:
            forecast_text += "\n💡 *Рекомендации:*\n"
            for rec in forecast['recommendations']:
                forecast_text += f"• {rec}\n"

        await message.answer(forecast_text)

    except Exception as e:
        logger.error(f"Error showing forecast: {e}")
        await message.answer("❌ Произошла ошибка при генерации прогноза")