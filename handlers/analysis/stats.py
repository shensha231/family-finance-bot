import sqlite3
from datetime import datetime
from telegram import Update
from telegram.ext import ContextTypes
from database.models import get_user_family
from services.analysis import get_financial_analysis, generate_personalized_advice

async def family_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает статистику семьи"""
    user_id = update.effective_user.id
    family = get_user_family(user_id)

    if not family:
        await update.message.reply_text("❌ Сначала создайте или присоединитесь к семье!")
        return

    family_id, family_name, family_code = family

    conn = sqlite3.connect('family_finance.db')
    cur = conn.cursor()

    # Общая статистика
    cur.execute('''
        SELECT 
            SUM(CASE WHEN amount > 0 THEN amount ELSE 0 END) as total_income,
            SUM(CASE WHEN amount < 0 THEN amount ELSE 0 END) as total_expenses,
            COUNT(*) as total_transactions
        FROM transactions 
        WHERE family_id = ?
    ''', (family_id,))

    result = cur.fetchone()
    total_income = result[0] or 0
    total_expenses = abs(result[1] or 0)
    total_transactions = result[2] or 0

    # Статистика по месяцам
    cur.execute('''
        SELECT 
            strftime('%Y-%m', date) as month,
            SUM(CASE WHEN amount > 0 THEN amount ELSE 0 END) as monthly_income,
            SUM(CASE WHEN amount < 0 THEN amount ELSE 0 END) as monthly_expenses
        FROM transactions 
        WHERE family_id = ?
        GROUP BY month
        ORDER BY month DESC
        LIMIT 3
    ''', (family_id,))

    monthly_stats = cur.fetchall()

    # Топ категории расходов
    cur.execute('''
        SELECT category, SUM(amount), COUNT(*)
        FROM transactions 
        WHERE family_id = ? AND amount < 0
        GROUP BY category 
        ORDER BY SUM(amount)
        LIMIT 5
    ''', (family_id,))

    top_expenses = cur.fetchall()

    conn.close()

    # Формируем сообщение
    stats_text = f"📊 **Статистика семьи: {family_name}**\n\n"
    stats_text += f"💰 **Общие показатели:**\n"
    stats_text += f"• Доходы: {total_income:.2f} руб.\n"
    stats_text += f"• Расходы: {total_expenses:.2f} руб.\n"
    stats_text += f"• Баланс: {total_income - total_expenses:.2f} руб.\n"
    stats_text += f"• Всего операций: {total_transactions}\n\n"

    if monthly_stats:
        stats_text += f"📅 **Последние 3 месяца:**\n"
        for month, income, expenses in monthly_stats:
            month_name = datetime.strptime(month, "%Y-%m").strftime("%B %Y")
            stats_text += f"• {month_name}: +{income or 0:.0f} / -{abs(expenses or 0):.0f} руб.\n"
        stats_text += "\n"

    if top_expenses:
        stats_text += f"📈 **Топ категории расходов:**\n"
        for category, amount, count in top_expenses:
            stats_text += f"• {category}: {abs(amount):.0f} руб. ({count} операций)\n"

    await update.message.reply_text(stats_text, parse_mode='Markdown')

async def smart_analysis(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Умный анализ финансов"""
    user_id = update.effective_user.id
    family = get_user_family(user_id)

    if not family:
        await update.message.reply_text("❌ Сначала создайте или присоединитесь к семье!")
        return

    family_id, family_name, family_code = family

    # Показываем, что бот анализирует
    thinking_msg = await update.message.reply_text("🧠 Анализирую ваши финансы...")

    try:
        # Получаем данные для анализа
        financial_data = get_financial_analysis(family_id)

        # Генерируем персонализированные советы
        advice = generate_personalized_advice(financial_data, family_name)

        # Удаляем сообщение "Анализирую..."
        await thinking_msg.delete()

        await update.message.reply_text(advice, parse_mode='Markdown')

    except Exception as e:
        await thinking_msg.delete()
        await update.message.reply_text(
            "❌ Произошла ошибка при анализе данных. "
            "Убедитесь, что у вас есть добавленные операции."
        )