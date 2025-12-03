"""
Обработчики для отчетов
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from database.db import Database
from services.analytics import AnalyticsService
from services.export import ExportService
from utils.formatters import format_amount, format_percentage
import logging

logger = logging.getLogger(__name__)
router = Router()


@router.message(Command("report"))
@router.message(F.text == "📅 Отчет за месяц")
async def cmd_monthly_report(message: Message, db: Database, user: dict):
    """Сгенерировать месячный отчет"""
    try:
        analytics = AnalyticsService(db)
        report = await analytics.generate_monthly_report(user.id)

        report_text = f"""
📊 *Месячный отчет: {report['month']}*

📈 *Основные показатели:*
💵 Доходы: {format_amount(report['total_income'])}
💸 Расходы: {format_amount(report['total_expense'])}
💰 Баланс: {format_amount(report['balance'])}
📈 Норма сбережений: {format_percentage(report['savings_rate'])}

📋 *Статистика:*
Всего операций: {report['transaction_count']}
Средний расход в день: {format_amount(report['average_daily_expense'])}
Самая крупная покупка: {format_amount(report['largest_expense'])}
Самый крупный доход: {format_amount(report['largest_income'])}
"""

        if report['top_categories']:
            report_text += "\n📂 *Топ категорий расходов:*\n"
            for category, amount in report['top_categories']:
                percentage = (amount / report['total_expense'] * 100) if report['total_expense'] > 0 else 0
                report_text += f"• {category}: {format_amount(amount)} ({percentage:.1f}%)\n"

        await message.answer(report_text)

    except Exception as e:
        logger.error(f"Error generating report: {e}")
        await message.answer("❌ Произошла ошибка при генерации отчета")


@router.message(F.text == "📁 Экспорт")
async def cmd_export_data(message: Message, db: Database, user: dict):
    """Экспорт данных"""
    try:
        export_service = ExportService(db)

        # Предлагаем форматы
        await message.answer(
            "📁 *Экспорт данных*\n\n"
            "Выберите формат экспорта:\n"
            "1. CSV (для Excel)\n"
            "2. JSON (для программ)\n"
            "3. Полный отчет\n\n"
            "Отправьте номер пункта (1-3):"
        )

    except Exception as e:
        logger.error(f"Error exporting data: {e}")
        await message.answer("❌ Произошла ошибка при экспорте данных")


@router.message(F.text.in_(["1", "2", "3"]))
async def process_export_format(message: Message, db: Database, user: dict):
    """Обработка выбора формата экспорта"""
    try:
        export_service = ExportService(db)

        if message.text == "1":
            # CSV экспорт
            csv_data = await export_service.export_to_csv(user.id, "all")

            # Сохраняем в файл
            filename = f"transactions_{user.id}_{datetime.now().strftime('%Y%m%d')}.csv"

            # В реальном боте нужно отправить файл
            await message.answer(
                f"✅ CSV файл готов\n"
                f"Файл: {filename}\n"
                f"Строк: {csv_data.count(chr(10))}\n\n"
                "В продакшене файл будет отправлен как документ."
            )

        elif message.text == "2":
            # JSON экспорт
            json_data = await export_service.export_to_json(user.id, "all")

            # Обрезаем если слишком длинный
            if len(json_data) > 4000:
                json_data = json_data[:4000] + "\n... (данные обрезаны)"

            await message.answer(
                f"📄 *JSON данные:*\n\n"
                f"```json\n{json_data}\n```"
            )

        elif message.text == "3":
            # Полный отчет
            report = await export_service.generate_financial_report(user.id, "month")

            report_text = f"""
📊 *Полный финансовый отчет*

📅 Период: {report['period']}
🕒 Сгенерирован: {report['generated_at']}

📈 *Сводка:*
Доходы: {format_amount(report['summary']['total_income'])}
Расходы: {format_amount(report['summary']['total_expense'])}
Баланс: {format_amount(report['summary']['balance'])}
Норма сбережений: {format_percentage(report['summary']['savings_rate'])}
Операций: {report['summary']['transaction_count']}
"""

            if report['categories']:
                report_text += "\n📂 *Категории расходов:*\n"
                for cat in report['categories'][:5]:
                    report_text += f"• {cat['name']}: {format_amount(cat['total'])} ({cat['percentage']:.1f}%)\n"

            if report['recommendations']:
                report_text += "\n💡 *Рекомендации:*\n"
                for rec in report['recommendations']:
                    report_text += f"• {rec}\n"

            await message.answer(report_text)

    except Exception as e:
        logger.error(f"Error processing export: {e}")
        await message.answer("❌ Произошла ошибка при экспорте данных")