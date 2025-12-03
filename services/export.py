"""
Сервис для экспорта данных
"""
import csv
import json
from typing import List, Dict, Any
from datetime import datetime
from io import StringIO
from database.db import Database


class ExportService:
    """Сервис для экспорта финансовых данных"""

    def __init__(self, db: Database):
        self.db = db

    async def export_to_csv(self, user_id: int, period: str = "all") -> str:
        """Экспорт транзакций в CSV"""
        transactions = await self.db.get_user_transactions(user_id, period)

        output = StringIO()
        writer = csv.writer(output)

        # Заголовки
        writer.writerow([
            'Дата', 'Тип', 'Категория', 'Сумма', 'Валюта',
            'Описание', 'Регулярная', 'Теги'
        ])

        # Данные
        for t in transactions:
            writer.writerow([
                t.date.strftime('%Y-%m-%d %H:%M'),
                'Доход' if t.transaction_type == 'income' else 'Расход',
                t.category.name if t.category else 'Без категории',
                t.amount,
                t.currency,
                t.description or '',
                'Да' if t.is_recurring else 'Нет',
                ', '.join(t.tags) if t.tags else ''
            ])

        return output.getvalue()

    async def export_to_json(self, user_id: int, period: str = "all") -> str:
        """Экспорт транзакций в JSON"""
        transactions = await self.db.get_user_transactions(user_id, period)

        data = []
        for t in transactions:
            data.append({
                'id': t.id,
                'date': t.date.isoformat(),
                'type': t.transaction_type,
                'category': t.category.name if t.category else None,
                'amount': t.amount,
                'currency': t.currency,
                'description': t.description,
                'is_recurring': t.is_recurring,
                'recurring_frequency': t.recurring_frequency,
                'tags': t.tags
            })

        return json.dumps(data, ensure_ascii=False, indent=2)

    async def generate_financial_report(self, user_id: int, period: str = "month") -> Dict[str, Any]:
        """Сгенерировать полный финансовый отчет"""
        summary = await self.db.get_transaction_summary(user_id, period)

        report = {
            'period': period,
            'generated_at': datetime.now().isoformat(),
            'summary': {
                'total_income': summary['total_income'],
                'total_expense': summary['total_expense'],
                'balance': summary['balance'],
                'savings_rate': summary['savings_rate'],
                'transaction_count': summary['transaction_count']
            },
            'categories': summary['categories'],
            'recommendations': self._generate_report_recommendations(summary)
        }

        return report

    def _generate_report_recommendations(self, summary: Dict[str, Any]) -> List[str]:
        """Сгенерировать рекомендации на основе отчета"""
        recommendations = []

        if summary['savings_rate'] < 10:
            recommendations.append("Увеличьте норму сбережений до 10-20% от дохода")

        if summary['total_expense'] > summary['total_income'] * 0.7:
            recommendations.append("Сократите расходы до 70% от дохода")

        # Анализ категорий
        if summary['categories']:
            largest_category = max(summary['categories'], key=lambda x: x['total'])
            if largest_category['percentage'] > 40:
                recommendations.append(
                    f"Основная статья расходов ({largest_category['name']}) составляет {largest_category['percentage']:.1f}%. Рассмотрите оптимизацию.")

        if not recommendations:
            recommendations.append("Финансовая ситуация стабильна. Продолжайте вести учет.")

        return recommendations