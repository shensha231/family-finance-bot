"""
Сервис для уведомлений
"""
import logging
from typing import List, Dict, Any
from datetime import datetime, timedelta
from aiogram import Bot
from database.db import Database

logger = logging.getLogger(__name__)


class NotificationService:
    """Сервис для отправки уведомлений"""

    def __init__(self, bot: Bot, db: Database):
        self.bot = bot
        self.db = db

    async def send_daily_summary(self, user_id: int):
        """Отправить ежедневную сводку"""
        try:
            # Получаем данные за сегодня
            today = datetime.now().date()
            transactions = await self.db.get_user_transactions(user_id, "day")

            if not transactions:
                return

            today_income = sum(t.amount for t in transactions if t.transaction_type == "income")
            today_expense = sum(t.amount for t in transactions if t.transaction_type == "expense")

            summary_text = f"""
📊 *Ежедневная сводка* ({today.strftime('%d.%m.%Y')})

💵 Сегодня заработано: {today_income:,.2f} ₽
💸 Сегодня потрачено: {today_expense:,.2f} ₽
💰 Итог за день: {(today_income - today_expense):,.2f} ₽

📋 Всего операций: {len(transactions)}

🎯 *Совет дня:* {'Отличный день! Продолжайте в том же духе!' if today_income > today_expense else 'Постарайтесь завтра тратить меньше!'}
"""

            await self.bot.send_message(user_id, summary_text)

        except Exception as e:
            logger.error(f"Error sending daily summary: {e}")

    async def send_budget_warning(self, user_id: int, category: str, spent: float, limit: float):
        """Отправить предупреждение о превышении бюджета"""
        warning_text = f"""
⚠️ *Внимание! Превышен бюджет*

Категория: {category}
Потрачено: {spent:,.2f} ₽
Лимит: {limit:,.2f} ₽
Превышение: {(spent - limit):,.2f} ₽

💡 *Рекомендация:* Сократите расходы по этой категории.
"""

        try:
            await self.bot.send_message(user_id, warning_text)
        except Exception as e:
            logger.error(f"Error sending budget warning: {e}")

    async def send_goal_reminder(self, user_id: int, goal_name: str, current: float, target: float, deadline: datetime):
        """Отправить напоминание о цели"""
        days_left = (deadline.date() - datetime.now().date()).days
        progress = (current / target * 100) if target > 0 else 0

        reminder_text = f"""
🎯 *Напоминание о цели*

Цель: {goal_name}
Текущий прогресс: {progress:.1f}% ({current:,.2f} ₽ из {target:,.2f} ₽)
Осталось дней: {days_left}

📈 *Чтобы успеть:* нужно откладывать {(target - current) / max(days_left, 1):,.2f} ₽ в день
"""

        try:
            await self.bot.send_message(user_id, reminder_text)
        except Exception as e:
            logger.error(f"Error sending goal reminder: {e}")