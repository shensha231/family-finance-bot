from telegram import Update
from telegram.ext import ContextTypes
from services.calculations import (
    calculate_compound_interest,
    calculate_mortgage_payment,
    calculate_inflation_impact,
    calculate_roi
)

async def start_calculation(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Запуск интерактивного калькулятора"""
    query = update.callback_query
    await query.answer()

    data = query.data
    formula_type = data.replace("calc_", "")

    context.user_data['current_formula'] = formula_type
    context.user_data['calculation_step'] = 0

    if formula_type == "compound":
        await query.edit_message_text(
            "📈 **КАЛЬКУЛЯТОР СЛОЖНЫХ ПРОЦЕНТОВ**\n\n"
            "Введите начальный капитал (C₀) в рублях:",
            parse_mode='Markdown'
        )
    elif formula_type == "mortgage":
        await query.edit_message_text(
            "🏠 **КАЛЬКУЛЯТОР ИПОТЕКИ**\n\n"
            "Введите сумму кредита в рублях:",
            parse_mode='Markdown'
        )
    elif formula_type == "inflation":
        await query.edit_message_text(
            "💰 **КАЛЬКУЛЯТОР ИНФЛЯЦИИ**\n\n"
            "Введите текущую сумму денег в рублях:",
            parse_mode='Markdown'
        )
    elif formula_type == "roi":
        await query.edit_message_text(
            "🎯 **КАЛЬКУЛЯТОР ROI**\n\n"
            "Введите сумму инвестиций в рублях:",
            parse_mode='Markdown'
        )

async def handle_calculation_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка ввода данных для калькулятора"""
    user_input = update.message.text
    user_id = update.effective_user.id

    if 'current_formula' not in context.user_data:
        # Если не в режиме калькулятора, обрабатываем как обычное сообщение
        from handlers.buttons import handle_buttons
        await handle_buttons(update, context)
        return

    formula_type = context.user_data['current_formula']
    step = context.user_data.get('calculation_step', 0)

    try:
        if formula_type == "compound":
            if step == 0:
                context.user_data['principal'] = float(user_input)
                context.user_data['calculation_step'] = 1
                await update.message.reply_text("Введите годовую процентную ставку (%):")
            elif step == 1:
                context.user_data['rate'] = float(user_input)
                context.user_data['calculation_step'] = 2
                await update.message.reply_text("Введите срок в годах:")
            elif step == 2:
                context.user_data['time'] = float(user_input)

                # Расчет
                principal = context.user_data['principal']
                rate = context.user_data['rate']
                time = context.user_data['time']

                future_value = calculate_compound_interest(principal, rate, time)
                interest_earned = future_value - principal

                result_text = f"""
📈 **РЕЗУЛЬТАТ РАСЧЕТА СЛОЖНЫХ ПРОЦЕНТОВ**

• Начальный капитал: {principal:,.2f} руб.
• Годовая ставка: {rate}%
• Срок: {time} лет
• **Будущая стоимость: {future_value:,.2f} руб.**
• Начисленные проценты: {interest_earned:,.2f} руб.

`Формула: C_n = {principal} × (1 + {rate / 100})^{time} = {future_value:,.2f}`
                """

                await update.message.reply_text(result_text, parse_mode='Markdown')
                context.user_data.clear()

        elif formula_type == "mortgage":
            if step == 0:
                context.user_data['principal'] = float(user_input)
                context.user_data['calculation_step'] = 1
                await update.message.reply_text("Введите годовую процентную ставку (%):")
            elif step == 1:
                context.user_data['rate'] = float(user_input)
                context.user_data['calculation_step'] = 2
                await update.message.reply_text("Введите срок кредита в годах:")
            elif step == 2:
                context.user_data['time'] = float(user_input)

                # Расчет
                principal = context.user_data['principal']
                rate = context.user_data['rate']
                time = context.user_data['time']

                monthly_payment = calculate_mortgage_payment(principal, rate, time)
                total_payment = monthly_payment * time * 12
                total_interest = total_payment - principal

                result_text = f"""
🏠 **РЕЗУЛЬТАТ РАСЧЕТА ИПОТЕКИ**

• Сумма кредита: {principal:,.2f} руб.
• Годовая ставка: {rate}%
• Срок: {time} лет
• **Ежемесячный платеж: {monthly_payment:,.2f} руб.**
• Общая сумма выплат: {total_payment:,.2f} руб.
• Общие проценты: {total_interest:,.2f} руб.

`Формула: a = {principal} × [({rate / 100 / 12} × (1+{rate / 100 / 12})^{time * 12}) / ((1+{rate / 100 / 12})^{time * 12} - 1)]`
                """

                await update.message.reply_text(result_text, parse_mode='Markdown')
                context.user_data.clear()

        elif formula_type == "inflation":
            if step == 0:
                context.user_data['amount'] = float(user_input)
                context.user_data['calculation_step'] = 1
                await update.message.reply_text("Введите годовую инфляцию (%):")
            elif step == 1:
                context.user_data['inflation_rate'] = float(user_input)
                context.user_data['calculation_step'] = 2
                await update.message.reply_text("Введите срок в годах:")
            elif step == 2:
                context.user_data['time'] = float(user_input)

                # Расчет
                amount = context.user_data['amount']
                inflation_rate = context.user_data['inflation_rate']
                time = context.user_data['time']

                future_value = calculate_inflation_impact(amount, inflation_rate, time)
                purchasing_power_loss = future_value - amount

                result_text = f"""
💰 **РЕЗУЛЬТАТ РАСЧЕТА ИНФЛЯЦИИ**

• Текущая сумма: {amount:,.2f} руб.
• Годовая инфляция: {inflation_rate}%
• Срок: {time} лет
• **Будущая стоимость: {future_value:,.2f} руб.**
• Потеря покупательной способности: {purchasing_power_loss:,.2f} руб.

💡 **Чтобы сохранить покупательную способность, ваш доход должен расти на {purchasing_power_loss / amount * 100:.1f}%**
                """

                await update.message.reply_text(result_text, parse_mode='Markdown')
                context.user_data.clear()

        elif formula_type == "roi":
            if step == 0:
                context.user_data['investment'] = float(user_input)
                context.user_data['calculation_step'] = 1
                await update.message.reply_text("Введите полученную прибыль в рублях:")
            elif step == 1:
                context.user_data['profit'] = float(user_input)

                # Расчет
                investment = context.user_data['investment']
                profit = context.user_data['profit']

                roi = calculate_roi(investment, profit)

                result_text = f"""
🎯 **РЕЗУЛЬТАТ РАСЧЕТА ROI**

• Инвестиции: {investment:,.2f} руб.
• Прибыль: {profit:,.2f} руб.
• **ROI: {roi:.1f}%**

`Формула: ROI = ({profit} / {investment}) × 100% = {roi:.1f}%`
                """

                await update.message.reply_text(result_text, parse_mode='Markdown')
                context.user_data.clear()

    except ValueError:
        await update.message.reply_text("❌ Пожалуйста, введите корректное число!")