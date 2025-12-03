"""
Обработчики для достижений
"""
from aiogram import Router, F
from aiogram.types import Message
from database.db import Database
from utils.formatters import format_amount
import logging

logger = logging.getLogger(__name__)
router = Router()


@router.message(F.text == "🏆 Достижения")
async def cmd_achievements(message: Message, db: Database, user: dict):
    """Показать достижения"""
    try:
        goals = await db.get_user_goals(user.id, include_completed=True)
        completed_goals = [g for g in goals if g.is_completed]

        # Получаем статистику транзакций
        summary = await db.get_transaction_summary(user.id, "all")

        achievements_text = "🏆 *Ваши достижения*\n\n"

        # Достижения по целям
        if completed_goals:
            achievements_text += "🎯 *Достигнутые цели:*\n"
            for goal in completed_goals[:5]:  # Показываем первые 5
                achievements_text += f"• {goal.name} - {format_amount(goal.target_amount, goal.currency)}\n"
            achievements_text += "\n"
        else:
            achievements_text += "🎯 *Достигнутых целей пока нет*\n\n"

        # Финансовые достижения
        achievements_text += "💰 *Финансовые показатели:*\n"

        if summary['total_income'] > 0:
            savings_rate = summary['savings_rate']

            if savings_rate >= 30:
                achievements_text += "🏅 *Эксперт по сбережениям* (норма сбережений >30%)\n"
            elif savings_rate >= 20:
                achievements_text += "🥈 *Отличный результат* (норма сбережений >20%)\n"
            elif savings_rate >= 10:
                achievements_text += "🥉 *Хороший старт* (норма сбережений >10%)\n"
            else:
                achievements_text += "📊 Работайте над увеличением нормы сбережений\n"

        if summary['transaction_count'] >= 100:
            achievements_text += f"📈 *Активный пользователь* ({summary['transaction_count']} транзакций)\n"
        elif summary['transaction_count'] >= 50:
            achievements_text += f"📊 *Регулярный учет* ({summary['transaction_count']} транзакций)\n"

        # Статистика
        achievements_text += f"\n📊 *Статистика:*\n"
        achievements_text += f"• Всего транзакций: {summary['transaction_count']}\n"
        achievements_text += f"• Общий доход: {format_amount(summary['total_income'])}\n"
        achievements_text += f"• Общие расходы: {format_amount(summary['total_expense'])}\n"
        achievements_text += f"• Норма сбережений: {summary['savings_rate']:.1f}%\n"

        await message.answer(achievements_text)

    except Exception as e:
        logger.error(f"Error showing achievements: {e}")
        await message.answer("❌ Произошла ошибка при загрузке достижений")