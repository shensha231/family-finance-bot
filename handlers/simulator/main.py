from telegram import Update
from telegram.ext import ContextTypes
from services.calculations import calculate_scenarios

async def financial_simulator(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Финансовый симулятор жизни - главная команда"""

    simulator_text = """
🎮 **ФИНАНСОВЫЙ СИМУЛЯТОР ЖИЗНИ**

Я помогу вам смоделировать разные финансовые сценарии и выбрать оптимальную стратегию!

📊 Доступные возможности:

🏠 Планирование целей:
/simulate_goal [цель] [лет] - Рассчитать сценарии накопления
Пример: /simulate_goal 1000000 10

💡 Используйте команду /formulas для точных математических расчетов!
    """

    await update.message.reply_text(simulator_text, parse_mode='Markdown')

async def simulate_goal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Симулятор накопления на цель"""

    if not context.args or len(context.args) < 2:
        await update.message.reply_text(
            "❌ Укажите параметры цели!**\n\n"
            "📝 **Формат:**\n"
            "`/simulate_goal [сумма] [лет]`\n\n"
            "💡 **Примеры:**\n"
            "`/simulate_goal 1000000 10` - Миллион за 10 лет\n"
            "`/simulate_goal 500000 3` - 500k за 3 года\n"
            "`/simulate_goal 2000000 5` - 2 млн за 5 лет",
            parse_mode='Markdown'
        )
        return

    try:
        goal_amount = float(context.args[0])
        years = int(context.args[1])
        current_savings = float(context.args[2]) if len(context.args) > 2 else 0

        if goal_amount <= 0 or years <= 0:
            await update.message.reply_text("❌ Сумма и срок должны быть положительными числами!")
            return

        # Рассчитываем сценарии
        scenarios = calculate_scenarios(goal_amount, years, 0, current_savings)

        response = f"🎯 **ФИНАНСОВЫЕ СЦЕНАРИИ**\n\n"
        response += f"**Цель: {goal_amount:,.0f} руб. за {years} лет\n"
        response += f"Текущие накопления: {current_savings:,.0f} руб.\n\n"

        for scenario in scenarios:
            response += f"{scenario['emoji']} **Сценарий '{scenario['name']}'**\n"
            response += f"*{scenario['description']}*\n"
            response += f"• Ежемесячный платеж: ~{scenario['monthly_payment']:,.0f} руб.\n"
            response += f"• Риск: {scenario['risk']}\n"
            response += f"• Вероятность успеха: {scenario['success_probability']}\n\n"

        response += "💡 **Как выбрать?**\n"
        response += "• 🔴 Если не любите риск\n• 🟡 Если готовы к умеренному риску\n• 🟢 Если уверены в росте доходов\n\n"
        response += "🧮 Используйте /formulas для точных расчетов"

        await update.message.reply_text(response, parse_mode='Markdown')

    except ValueError as e:
        await update.message.reply_text(
            "❌ **Ошибка в формате!**\n\n"
            "Убедитесь, что:\n"
            "• Сумма - число (можно с точкой)\n"
            "• Срок - целое число лет\n"
            "• Накопления - число (необязательно)\n\n"
            "✅ **Правильный формат:**\n"
            "`/simulate_goal 1000000 10 50000`",
            parse_mode='Markdown'
        )