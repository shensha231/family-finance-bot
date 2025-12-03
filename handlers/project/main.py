from telegram import Update
from telegram.ext import ContextTypes

async def project_analysis(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Научный анализ для проекта"""
    await update.message.reply_text(
        "🔬 **НАУЧНЫЙ АНАЛИЗ ДЛЯ ПРОЕКТА**\n\n"
        "Используйте команды:\n"
        "• `/formulas` - Математические формулы из учебника с гиперссылками\n"
        "• `/smart_analysis` - Анализ вашего бюджета\n"
        "• `/simulate_goal` - Финансовое моделирование\n\n"
        "Все функции используют реальные математические модели из учебника!",
        parse_mode='Markdown'
    )

async def math_analysis(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Математические модели"""
    await update.message.reply_text(
        "📐 **МАТЕМАТИЧЕСКИЕ МОДЕЛИ**\n\n"
        "Используйте команду `/formulas` для доступа к:\n"
        "• Формулам сложных процентов с гиперссылками\n"
        "• Расчетам ипотечных платежей\n"
        "• Анализу инфляции\n"
        "• Статистическим формулам\n"
        "• ROI и инвестиционным расчетам\n\n"
        "Все формулы взяты из учебника по финансовой математике!",
        parse_mode='Markdown'
    )