from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CallbackQueryHandler

async def show_formulas_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Меню математических формул из учебника"""
    keyboard = [
        [InlineKeyboardButton("📈 Сложные проценты", callback_data="formula_compound")],
        [InlineKeyboardButton("🏠 Ипотечные платежи", callback_data="formula_mortgage")],
        [InlineKeyboardButton("💰 Инфляция и цены", callback_data="formula_inflation")],
        [InlineKeyboardButton("💳 Кредиты и займы", callback_data="formula_loans")],
        [InlineKeyboardButton("📊 Статистические формулы", callback_data="formula_stats")],
        [InlineKeyboardButton("🎯 ROI и инвестиции", callback_data="formula_roi")],
        [InlineKeyboardButton("🔙 Назад в меню", callback_data="back_to_menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "🧮 **МАТЕМАТИЧЕСКИЕ ФОРМУЛЫ ИЗ УЧЕБНИКА**\n\n"
        "Выберите категорию формул для расчета:",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

async def handle_formula_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик выбора формул"""
    query = update.callback_query
    await query.answer()

    data = query.data

    if data == "formula_compound":
        await show_compound_interest_formula(query, context)
    elif data == "formula_mortgage":
        await show_mortgage_formula(query, context)
    elif data == "formula_inflation":
        await show_inflation_formula(query, context)
    elif data == "formula_loans":
        await show_loans_formula(query, context)
    elif data == "formula_stats":
        await show_stats_formula(query, context)
    elif data == "formula_roi":
        await show_roi_formula(query, context)
    elif data == "back_formulas":
        await show_formulas_menu_from_callback(query, context)
    elif data == "back_to_menu":
        await query.delete_message()
        await query.message.reply_text("Возвращаюсь в главное меню...")

async def show_formulas_menu_from_callback(query, context):
    """Показ меню формул из callback"""
    keyboard = [
        [InlineKeyboardButton("📈 Сложные проценты", callback_data="formula_compound")],
        [InlineKeyboardButton("🏠 Ипотечные платежи", callback_data="formula_mortgage")],
        [InlineKeyboardButton("💰 Инфляция и цены", callback_data="formula_inflation")],
        [InlineKeyboardButton("💳 Кредиты и займы", callback_data="formula_loans")],
        [InlineKeyboardButton("📊 Статистические формулы", callback_data="formula_stats")],
        [InlineKeyboardButton("🎯 ROI и инвестиции", callback_data="formula_roi")],
        [InlineKeyboardButton("🔙 Назад в меню", callback_data="back_to_menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(
        "🧮 **МАТЕМАТИЧЕСКИЕ ФОРМУЛЫ ИЗ УЧЕБНИКА**\n\n"
        "Выберите категорию формул для расчета:",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )