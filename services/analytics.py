"""
Сервис для аналитики и отчетов
"""
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import io
import pandas as pd
from database.db import Database

logger = logging.getLogger(__name__)


class AnalyticsService:
    """Сервис для аналитики финансовых данных"""

    def __init__(self, db: Database):
        self.db = db

    async def generate_monthly_report(self, user_id: int, month: Optional[int] = None, year: Optional[int] = None) -> \
    Dict[str, Any]:
        """Сгенерировать месячный отчет"""
        if month is None:
            month = datetime.now().month
        if year is None:
            year = datetime.now().year

        # Получаем транзакции за месяц
        start_date = datetime(year, month, 1)
        if month == 12:
            end_date = datetime(year + 1, 1, 1)
        else:
            end_date = datetime(year, month + 1, 1)

        transactions = await self.db.get_user_transactions(user_id, "all")
        monthly_transactions = [
            t for t in transactions
            if start_date <= t.date < end_date
        ]

        # Анализируем доходы и расходы
        income = sum(t.amount for t in monthly_transactions if t.transaction_type == "income")
        expense = sum(t.amount for t in monthly_transactions if t.transaction_type == "expense")
        balance = income - expense

        # Группируем по категориям
        categories = {}
        for t in monthly_transactions:
            if t.transaction_type == "expense" and t.category:
                category_name = t.category.name if hasattr(t.category, 'name') else "Без категории"
                categories[category_name] = categories.get(category_name, 0) + t.amount

        # Топ категорий расходов
        top_categories = sorted(categories.items(), key=lambda x: x[1], reverse=True)[:5]

        return {
            "month": f"{month:02d}/{year}",
            "total_income": income,
            "total_expense": expense,
            "balance": balance,
            "savings_rate": (balance / income * 100) if income > 0 else 0,
            "transaction_count": len(monthly_transactions),
            "top_categories": top_categories,
            "average_daily_expense": expense / 30 if monthly_transactions else 0,
            "largest_expense": max((t.amount for t in monthly_transactions if t.transaction_type == "expense"),
                                   default=0),
            "largest_income": max((t.amount for t in monthly_transactions if t.transaction_type == "income"), default=0)
        }

    async def generate_spending_chart(self, user_id: int, period: str = "month") -> Optional[bytes]:
        """Сгенерировать график расходов"""
        try:
            transactions = await self.db.get_user_transactions(user_id, period)

            if not transactions:
                return None

            # Фильтруем только расходы
            expenses = [t for t in transactions if t.transaction_type == "expense"]

            if not expenses:
                return None

            # Группируем по категориям
            categories = {}
            for t in expenses:
                if t.category:
                    category_name = t.category.name if hasattr(t.category, 'name') else "Без категории"
                    categories[category_name] = categories.get(category_name, 0) + t.amount

            # Создаем график
            plt.figure(figsize=(10, 6))

            if len(categories) <= 5:
                # Круговой график для небольшого количества категорий
                labels = list(categories.keys())
                sizes = list(categories.values())

                plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
                plt.axis('equal')
                plt.title(f'Расходы по категориям ({period})')
            else:
                # Столбчатый график для многих категорий
                labels = list(categories.keys())
                values = list(categories.values())

                plt.bar(labels, values)
                plt.xticks(rotation=45, ha='right')
                plt.title(f'Расходы по категориям ({period})')
                plt.ylabel('Сумма (руб.)')
                plt.tight_layout()

            # Сохраняем в байты
            buf = io.BytesIO()
            plt.savefig(buf, format='png', dpi=100)
            plt.close()
            buf.seek(0)

            return buf.getvalue()

        except Exception as e:
            logger.error(f"Error generating chart: {e}")
            return None

    async def get_spending_trends(self, user_id: int, months: int = 6) -> Dict[str, Any]:
        """Получить тренды расходов"""
        trends = []
        current_date = datetime.now()

        for i in range(months):
            month_date = current_date.replace(day=1) - timedelta(days=30 * i)
            report = await self.generate_monthly_report(
                user_id,
                month_date.month,
                month_date.year
            )

            trends.append({
                "month": report["month"],
                "income": report["total_income"],
                "expense": report["total_expense"],
                "balance": report["balance"],
                "savings_rate": report["savings_rate"]
            })

        # Анализируем тренды
        if len(trends) >= 2:
            income_change = ((trends[0]["income"] - trends[1]["income"]) / trends[1]["income"] * 100) if trends[1][
                                                                                                             "income"] > 0 else 0
            expense_change = ((trends[0]["expense"] - trends[1]["expense"]) / trends[1]["expense"] * 100) if trends[1][
                                                                                                                 "expense"] > 0 else 0
        else:
            income_change = expense_change = 0

        return {
            "trends": trends,
            "income_change": income_change,
            "expense_change": expense_change,
            "average_income": sum(t["income"] for t in trends) / len(trends) if trends else 0,
            "average_expense": sum(t["expense"] for t in trends) / len(trends) if trends else 0,
            "average_savings_rate": sum(t["savings_rate"] for t in trends) / len(trends) if trends else 0
        }