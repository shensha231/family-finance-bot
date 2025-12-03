import sqlite3
from datetime import datetime
from telegram import Update
from telegram.ext import ContextTypes
from database.models import get_user_family

async def add_transaction(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Добавление транзакции"""
    user_id = update.effective_user.id
    family = get_user_family(user_id)

    if not family:
        await update.message.reply_text("❌ Сначала создайте или присоединитесь к семье!")
        return

    if context.args and len(context.args) >= 2:
        try:
            amount = float(context.args[0])
            category = context.args[1]
            description = " ".join(context.args[2:]) if len(context.args) > 2 else ""

            family_id = family[0]

            conn = sqlite3.connect('family_finance.db')
            cur = conn.cursor()
            cur.execute(
                """INSERT INTO transactions 
                (user_id, family_id, amount, category, description, date) 
                VALUES (?, ?, ?, ?, ?, ?)""",
                (user_id, family_id, amount, category, description, datetime.now().isoformat())
            )
            conn.commit()
            conn.close()

            operation_type = "💵 Доход" if amount > 0 else "🛒 Расход"
            emoji = "✅" if amount > 0 else "📝"
            await update.message.reply_text(
                f"{emoji} **{operation_type} добавлен**\n\n"
                f"📁 Категория: {category}\n"
                f"💰 Сумма: {abs(amount):.2f} руб.\n"
                f"📋 Описание: {description if description else 'нет'}",
                parse_mode='Markdown'
            )

        except ValueError:
            await update.message.reply_text(
                "❌ **Ошибка формата!**\n\n"
                "📝 **Правильный формат:**\n"
                "`/add СУММА КАТЕГОРИЯ [описание]`\n\n"
                "💡 **Примеры:**\n"
                "`/add 50000 зарплата`\n"
                "`/add -1500 продукты еда на неделю`\n"
                "`/add -500 транспорт такси до работы`",
                parse_mode='Markdown'
            )
    else:
        await update.message.reply_text(
            "❌ **Недостаточно параметров!**\n\n"
            "📝 **Правильный формат:**\n"
            "`/add СУММА КАТЕГОРИЯ [описание]`\n\n"
            "💡 **Примеры:**\n"
            "`/add 50000 зарплата`\n"
            "`/add -1500 продукты`\n"
            "`/add -500 транспорт такси`",
            parse_mode='Markdown'
        )