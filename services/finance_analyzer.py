# services/finance_analyzer.py
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
from sqlalchemy import select, func, and_, extract
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Transaction, Category
from config.settings import settings

logger = logging.getLogger(__name__)


class FinanceAnalyzer:
    """Анализирует финансовые данные пользователя"""

    def __init__(self, db_session: AsyncSession, user_id: int):
        self.db = db_session
        self.user_id = user_id
        self.category_groups = settings.get_category_groups()

    async def get_monthly_summary(self, months_back: int = 3) -> Dict[str, Any]:
        """Получает сводку за несколько месяцев"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30 * months_back)

        try:
            # Получаем транзакции пользователя
            stmt = select(Transaction).where(
                and_(
                    Transaction.user_id == self.user_id,
                    Transaction.date >= start_date,
                    Transaction.date <= end_date
                )
            ).order_by(Transaction.date.desc())

            result = await self.db.execute(stmt)
            transactions = result.scalars().all()

            if not transactions:
                logger.info(f"Пользователь {self.user_id} не имеет транзакций за период")
                return self._get_empty_summary(months_back)

            # Группируем по месяцам
            monthly_data = {}
            for t in transactions:
                month_key = t.date.strftime("%Y-%m")
                if month_key not in monthly_data:
                    monthly_data[month_key] = {
                        'income': 0,
                        'expense': 0,
                        'categories': {},
                        'transactions': [],
                        'date': t.date
                    }

                if t.transaction_type == 'income':
                    monthly_data[month_key]['income'] += t.amount
                else:
                    monthly_data[month_key]['expense'] += t.amount

                    # Получаем категорию
                    category_name = "без категории"
                    if t.category_id:
                        cat_stmt = select(Category.name).where(Category.id == t.category_id)
                        cat_result = await self.db.execute(cat_stmt)
                        cat = cat_result.scalar_one_or_none()
                        if cat:
                            category_name = cat.lower()

                    monthly_data[month_key]['categories'][category_name] = \
                        monthly_data[month_key]['categories'].get(category_name, 0) + t.amount

                monthly_data[month_key]['transactions'].append(t)

            # Получаем текущий баланс
            current_balance = await self._get_current_balance()

            # Анализируем тренды
            analysis = {
                'months': monthly_data,
                'total_income': sum(m['income'] for m in monthly_data.values()),
                'total_expense': sum(m['expense'] for m in monthly_data.values()),
                'avg_monthly_income': 0,
                'avg_monthly_expense': 0,
                'savings_rate': 0,
                'current_balance': current_balance,
                'trends': await self._analyze_trends(monthly_data),
                'top_categories': await self._get_top_categories(monthly_data),
                'problems': [],
                'category_analysis': {},
                'recommendations': []
            }

            # Рассчитываем средние значения
            if monthly_data:
                analysis['avg_monthly_income'] = analysis['total_income'] / len(monthly_data)
                analysis['avg_monthly_expense'] = analysis['total_expense'] / len(monthly_data)
                if analysis['total_income'] > 0:
                    analysis['savings_rate'] = (
                            (analysis['total_income'] - analysis['total_expense']) /
                            analysis['total_income'] * 100
                    )

            # Выявляем проблемы
            analysis['problems'] = await self.identify_problems(analysis)
            analysis['category_analysis'] = await self._analyze_categories(monthly_data)

            logger.info(f"Сформирован анализ для пользователя {self.user_id}: {len(transactions)} транзакций")
            return analysis

        except Exception as e:
            logger.error(f"Ошибка при анализе финансов: {e}")
            return self._get_empty_summary(months_back)

    def _get_empty_summary(self, months_back: int) -> Dict[str, Any]:
        """Возвращает пустой анализ"""
        return {
            'months': {},
            'total_income': 0,
            'total_expense': 0,
            'avg_monthly_income': 0,
            'avg_monthly_expense': 0,
            'savings_rate': 0,
            'current_balance': 0,
            'trends': {'income_trend': 'stable', 'expense_trend': 'stable', 'month_count': 0},
            'top_categories': [],
            'problems': [],
            'category_analysis': {},
            'recommendations': ['Начните с добавления транзакций для анализа']
        }

    async def _get_current_balance(self) -> float:
        """Получает текущий баланс пользователя"""
        try:
            # Сумма доходов
            income_stmt = select(func.sum(Transaction.amount)).where(
                and_(
                    Transaction.user_id == self.user_id,
                    Transaction.transaction_type == 'income'
                )
            )
            income_result = await self.db.execute(income_stmt)
            total_income = income_result.scalar() or 0

            # Сумма расходов
            expense_stmt = select(func.sum(Transaction.amount)).where(
                and_(
                    Transaction.user_id == self.user_id,
                    Transaction.transaction_type == 'expense'
                )
            )
            expense_result = await self.db.execute(expense_stmt)
            total_expense = expense_result.scalar() or 0

            return total_income - total_expense
        except Exception as e:
            logger.error(f"Ошибка при расчете баланса: {e}")
            return 0

    async def _analyze_trends(self, monthly_data: Dict) -> Dict[str, str]:
        """Анализирует финансовые тренды"""
        trends = {
            'income_trend': 'stable',
            'expense_trend': 'stable',
            'month_count': len(monthly_data),
            'balance_trend': 'stable'
        }

        if len(monthly_data) < 2:
            return trends

        # Сортируем месяцы по дате
        sorted_months = sorted(monthly_data.keys())

        # Доходы
        incomes = [monthly_data[m]['income'] for m in sorted_months]
        if incomes[-1] > incomes[0] * 1.15:
            trends['income_trend'] = 'growing'
        elif incomes[-1] < incomes[0] * 0.85:
            trends['income_trend'] = 'declining'

        # Расходы
        expenses = [monthly_data[m]['expense'] for m in sorted_months]
        if expenses[-1] > expenses[0] * 1.15:
            trends['expense_trend'] = 'growing'
        elif expenses[-1] < expenses[0] * 0.85:
            trends['expense_trend'] = 'declining'

        # Баланс
        balances = [monthly_data[m]['income'] - monthly_data[m]['expense'] for m in sorted_months]
        if balances[-1] > balances[0] * 1.15:
            trends['balance_trend'] = 'growing'
        elif balances[-1] < balances[0] * 0.85:
            trends['balance_trend'] = 'declining'

        return trends

    async def _get_top_categories(self, monthly_data: Dict) -> List[Tuple[str, float]]:
        """Возвращает топ категорий расходов"""
        all_categories = {}
        for month_data in monthly_data.values():
            for category, amount in month_data['categories'].items():
                all_categories[category] = all_categories.get(category, 0) + amount

        # Сортируем по убыванию суммы
        sorted_categories = sorted(all_categories.items(), key=lambda x: x[1], reverse=True)
        return sorted_categories[:10]

    async def _analyze_categories(self, monthly_data: Dict) -> Dict[str, Any]:
        """Анализирует расходы по группам категорий"""
        category_analysis = {
            'by_group': {},
            'high_spending_categories': [],
            'unusual_spending': []
        }

        # Анализируем по группам
        for group_name, group_categories in self.category_groups.items():
            group_total = 0
            for month_data in monthly_data.values():
                for category, amount in month_data['categories'].items():
                    if any(gc in category for gc in group_categories):
                        group_total += amount

            if group_total > 0:
                category_analysis['by_group'][group_name] = {
                    'total': group_total,
                    'categories': group_categories
                }

        # Определяем категории с высокими расходами
        all_categories = {}
        for month_data in monthly_data.values():
            for category, amount in month_data['categories'].items():
                all_categories[category] = all_categories.get(category, 0) + amount

        total_expenses = sum(all_categories.values())
        if total_expenses > 0:
            for category, amount in all_categories.items():
                percentage = (amount / total_expenses) * 100
                if percentage > 30:  # Категория занимает >30%
                    category_analysis['high_spending_categories'].append({
                        'category': category,
                        'amount': amount,
                        'percentage': percentage
                    })

        return category_analysis

    async def identify_problems(self, analysis: Dict) -> List[Dict[str, Any]]:
        """Выявляет финансовые проблемы"""
        problems = []

        # 1. Дефицит бюджета
        if analysis['total_expense'] > analysis['total_income']:
            deficit = analysis['total_expense'] - analysis['total_income']
            avg_deficit = deficit / analysis['trends']['month_count'] if analysis['trends'][
                                                                             'month_count'] > 0 else deficit

            problems.append({
                'type': 'deficit',
                'severity': 'critical',
                'title': '❌ Расходы превышают доходы',
                'message': f'Дефицит бюджета: {avg_deficit:,.0f}₽ в месяц',
                'advice': 'Немедленно сократите расходы или найдите дополнительные источники дохода'
            })

        # 2. Низкая норма сбережений
        elif analysis['savings_rate'] < 10:
            problems.append({
                'type': 'low_savings',
                'severity': 'warning',
                'title': '⚠️ Низкая норма сбережений',
                'message': f'Вы откладываете всего {analysis["savings_rate"]:.1f}% дохода',
                'advice': 'Стремитесь к 20-30% для финансовой стабильности'
            })

        # 3. Растущие расходы
        if analysis['trends']['expense_trend'] == 'growing':
            problems.append({
                'type': 'expense_growth',
                'severity': 'warning',
                'title': '📈 Расходы растут',
                'message': 'Заметна тенденция к увеличению расходов',
                'advice': 'Проанализируйте новые статьи расходов и установите лимиты'
            })

        # 4. Падающие доходы
        if analysis['trends']['income_trend'] == 'declining':
            problems.append({
                'type': 'income_decline',
                'severity': 'warning',
                'title': '📉 Доходы снижаются',
                'message': 'Заметна тенденция к снижению доходов',
                'advice': 'Рассмотрите возможности дополнительного заработка'
            })

        # 5. Анализ топ категорий
        for category, amount in analysis.get('top_categories', [])[:5]:
            total_expense = analysis['total_expense']
            if total_expense > 0:
                percentage = (amount / total_expense) * 100

                if percentage > 25:  # Категория занимает >25%
                    problems.append({
                        'type': 'category_dominance',
                        'severity': 'info',
                        'category': category,
                        'title': f'🎯 {category.title()} - основная статья расходов',
                        'message': f'{category.title()} занимает {percentage:.1f}% бюджета',
                        'advice': self._get_category_specific_advice(category, percentage)
                    })

        # 6. Отрицательный баланс
        if analysis['current_balance'] < 0:
            problems.append({
                'type': 'negative_balance',
                'severity': 'critical',
                'title': '💸 Отрицательный баланс',
                'message': f'Ваш баланс: {analysis["current_balance"]:,.0f}₽',
                'advice': 'Срочно сократите расходы и рассмотрите варианты увеличения доходов'
            })

        return problems

    def _get_category_specific_advice(self, category: str, percentage: float) -> str:
        """Генерирует советы по конкретной категории"""
        category_lower = category.lower()

        # Проверяем принадлежность к группам
        if any(food_cat in category_lower for food_cat in settings.FOOD_CATEGORIES):
            return "🍽️ Советы по экономии на еде: покупайте оптом, готовьте дома, используйте cashback"

        elif any(trans_cat in category_lower for trans_cat in settings.TRANSPORT_CATEGORIES):
            return "🚗 Советы по транспорту: общественный транспорт, каршеринг, планирование маршрутов"

        elif any(ent_cat in category_lower for ent_cat in settings.ENTERTAINMENT_CATEGORIES):
            return "🎭 Развлечения: ищите акции, бесплатные мероприятия, домашний кинотеатр"

        elif any(house_cat in category_lower for house_cat in settings.HOUSING_CATEGORIES):
            return "🏠 Жилье: оптимизация коммунальных платежей, пересмотр тарифов"

        elif any(health_cat in category_lower for health_cat in settings.HEALTH_CATEGORIES):
            return "🏥 Здоровье: профилактика, ДМС, покупка лекарств по рецепту"

        return f"Проанализируйте траты в категории '{category}' и установите месячный лимит"

    async def get_category_breakdown(self) -> Dict[str, float]:
        """Получает разбивку расходов по категориям за последний месяц"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)

        try:
            # Получаем расходы с категориями
            stmt = select(
                Category.name,
                func.sum(Transaction.amount).label('total')
            ).join(
                Transaction, Transaction.category_id == Category.id
            ).where(
                and_(
                    Transaction.user_id == self.user_id,
                    Transaction.transaction_type == 'expense',
                    Transaction.date >= start_date,
                    Transaction.date <= end_date
                )
            ).group_by(Category.name)

            result = await self.db.execute(stmt)
            categories_data = result.all()

            breakdown = {}
            for category_name, total in categories_data:
                if category_name:
                    breakdown[category_name.lower()] = total

            return breakdown

        except Exception as e:
            logger.error(f"Ошибка при получении разбивки категорий: {e}")
            return {}

    async def get_user_statistics(self) -> Dict[str, Any]:
        """Получает базовую статистику пользователя"""
        try:
            # Общее количество транзакций
            total_stmt = select(func.count(Transaction.id)).where(
                Transaction.user_id == self.user_id
            )
            total_result = await self.db.execute(total_stmt)
            total_transactions = total_result.scalar() or 0

            # Количество за месяц
            month_start = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            month_stmt = select(func.count(Transaction.id)).where(
                and_(
                    Transaction.user_id == self.user_id,
                    Transaction.date >= month_start
                )
            )
            month_result = await self.db.execute(month_stmt)
            month_transactions = month_result.scalar() or 0

            # Категории
            categories_stmt = select(func.count(Category.id)).where(
                Category.user_id == self.user_id
            )
            categories_result = await self.db.execute(categories_stmt)
            total_categories = categories_result.scalar() or 0

            # Цели (с обработкой ошибки импорта)
            total_goals = 0
            try:
                from database.models import Goal
                goals_stmt = select(func.count(Goal.id)).where(
                    Goal.user_id == self.user_id
                )
                goals_result = await self.db.execute(goals_stmt)
                total_goals = goals_result.scalar() or 0
            except ImportError:
                logger.debug("Модель Goal не найдена, пропускаем подсчет целей")

            return {
                'total_transactions': total_transactions,
                'month_transactions': month_transactions,
                'total_categories': total_categories,
                'total_goals': total_goals,
                'first_transaction': await self._get_first_transaction_date(),
                'last_transaction': await self._get_last_transaction_date()
            }

        except Exception as e:
            logger.error(f"Ошибка при получении статистики: {e}")
            return {}

    async def _get_first_transaction_date(self) -> Optional[datetime]:
        """Получает дату первой транзакции"""
        try:
            stmt = select(Transaction.date).where(
                Transaction.user_id == self.user_id
            ).order_by(Transaction.date).limit(1)

            result = await self.db.execute(stmt)
            date = result.scalar_one_or_none()
            return date
        except:
            return None

    async def _get_last_transaction_date(self) -> Optional[datetime]:
        """Получает дату последней транзакции"""
        try:
            stmt = select(Transaction.date).where(
                Transaction.user_id == self.user_id
            ).order_by(Transaction.date.desc()).limit(1)

            result = await self.db.execute(stmt)
            date = result.scalar_one_or_none()
            return date
        except:
            return None

    async def format_for_ai(self, analysis: Dict) -> str:
        """Форматирует данные для AI анализа"""
        formatted = f"""
ФИНАНСОВЫЙ ПРОФИЛЬ ПОЛЬЗОВАТЕЛЯ:

📊 ОБЩАЯ СТАТИСТИКА:
• Период анализа: {analysis['trends']['month_count']} месяцев
• Общий доход: {analysis['total_income']:,.0f}₽
• Общие расходы: {analysis['total_expense']:,.0f}₽
• Норма сбережений: {analysis['savings_rate']:.1f}%
• Текущий баланс: {analysis['current_balance']:,.0f}₽

📈 ТРЕНДЫ:
• Доходы: {analysis['trends']['income_trend']}
• Расходы: {analysis['trends']['expense_trend']}
• Баланс: {analysis['trends']['balance_trend']}

📅 ПОМЕСЯЧНЫЙ ОТЧЕТ:"""

        for month, data in sorted(analysis['months'].items()):
            savings = data['income'] - data['expense']
            savings_percent = (savings / data['income'] * 100) if data['income'] > 0 else 0

            formatted += f"\n\n📅 {month}:"
            formatted += f"\n  • Доход: {data['income']:,.0f}₽"
            formatted += f"\n  • Расход: {data['expense']:,.0f}₽"
            formatted += f"\n  • Сбережения: {savings:,.0f}₽ ({savings_percent:.1f}%)"

            if data['categories']:
                top_3 = sorted(data['categories'].items(), key=lambda x: x[1], reverse=True)[:3]
                formatted += "\n  • Топ категории расходов:"
                for cat, amount in top_3:
                    percent = (amount / data['expense'] * 100) if data['expense'] > 0 else 0
                    formatted += f"\n    - {cat.title()}: {amount:,.0f}₽ ({percent:.1f}%)"

        if analysis['top_categories']:
            formatted += "\n\n🏆 ТОП-5 КАТЕГОРИЙ РАСХОДОВ:"
            for i, (cat, amount) in enumerate(analysis['top_categories'][:5], 1):
                percent = (amount / analysis['total_expense'] * 100) if analysis['total_expense'] > 0 else 0
                formatted += f"\n{i}. {cat.title()}: {amount:,.0f}₽ ({percent:.1f}%)"

        if analysis['problems']:
            formatted += "\n\n🚨 ВЫЯВЛЕННЫЕ ПРОБЛЕМЫ:"
            for problem in analysis['problems']:
                formatted += f"\n• {problem['title']}: {problem['message']}"

        if analysis['category_analysis'].get('high_spending_categories'):
            formatted += "\n\n⚠️ КАТЕГОРИИ С ВЫСОКИМИ РАСХОДАМИ:"
            for cat_data in analysis['category_analysis']['high_spending_categories'][:3]:
                formatted += f"\n• {cat_data['category'].title()}: {cat_data['amount']:,.0f}₽ ({cat_data['percentage']:.1f}%)"

        formatted += "\n\n💡 ЗАДАЧА ДЛЯ AI:"
        formatted += "\n1. Проанализируй эти данные как финансовый эксперт"
        formatted += "\n2. Выяви скрытые проблемы"
        formatted += "\n3. Дай конкретные советы с цифрами"
        formatted += "\n4. Предложи бюджет на следующий месяц"
        formatted += "\n5. Включи практические лайфхаки"
        formatted += "\n6. Будь конкретным и мотивирующим!"

        return formatted

    async def get_monthly_insights(self) -> Dict[str, Any]:
        """Получает ключевые инсайты за последний месяц"""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=30)

            # Получаем транзакции за месяц
            stmt = select(Transaction).where(
                and_(
                    Transaction.user_id == self.user_id,
                    Transaction.date >= start_date,
                    Transaction.date <= end_date
                )
            )

            result = await self.db.execute(stmt)
            transactions = result.scalars().all()

            if not transactions:
                return {
                    'total_transactions': 0,
                    'total_income': 0,
                    'total_expense': 0,
                    'most_expensive_category': None,
                    'most_frequent_category': None,
                    'biggest_transaction': None,
                    'average_daily_spending': 0
                }

            # Анализируем транзакции
            income = 0
            expense = 0
            category_spending = {}
            category_frequency = {}
            biggest_amount = 0
            biggest_transaction = None

            for t in transactions:
                if t.transaction_type == 'income':
                    income += t.amount
                else:
                    expense += t.amount

                    # Категория
                    category_name = "без категории"
                    if t.category_id:
                        cat_stmt = select(Category.name).where(Category.id == t.category_id)
                        cat_result = await self.db.execute(cat_stmt)
                        cat = cat_result.scalar_one_or_none()
                        if cat:
                            category_name = cat.lower()

                    # Сумма по категории
                    category_spending[category_name] = category_spending.get(category_name, 0) + t.amount

                    # Частота по категории
                    category_frequency[category_name] = category_frequency.get(category_name, 0) + 1

                    # Самая большая транзакция
                    if t.amount > biggest_amount:
                        biggest_amount = t.amount
                        biggest_transaction = {
                            'amount': t.amount,
                            'description': t.description,
                            'category': category_name,
                            'date': t.date
                        }

            # Находим самую дорогую категорию
            most_expensive_category = None
            if category_spending:
                most_expensive_category = max(category_spending.items(), key=lambda x: x[1])

            # Находим самую частую категорию
            most_frequent_category = None
            if category_frequency:
                most_frequent_category = max(category_frequency.items(), key=lambda x: x[1])

            # Средние дневные расходы
            days_in_month = 30
            average_daily_spending = expense / days_in_month if days_in_month > 0 else 0

            return {
                'total_transactions': len(transactions),
                'total_income': income,
                'total_expense': expense,
                'most_expensive_category': most_expensive_category,
                'most_frequent_category': most_frequent_category,
                'biggest_transaction': biggest_transaction,
                'average_daily_spending': average_daily_spending,
                'balance': income - expense
            }

        except Exception as e:
            logger.error(f"Ошибка при получении инсайтов: {e}")
            return {}

    async def get_spending_patterns(self) -> Dict[str, Any]:
        """Анализирует паттерны расходов"""
        try:
            # Получаем все расходы пользователя
            stmt = select(Transaction).where(
                and_(
                    Transaction.user_id == self.user_id,
                    Transaction.transaction_type == 'expense'
                )
            ).order_by(Transaction.date)

            result = await self.db.execute(stmt)
            transactions = result.scalars().all()

            if len(transactions) < 10:
                return {
                    'has_enough_data': False,
                    'message': 'Недостаточно данных для анализа паттернов'
                }

            patterns = {
                'has_enough_data': True,
                'daily_patterns': {},
                'weekly_patterns': {},
                'monthly_patterns': {},
                'recurring_expenses': []
            }

            # Анализируем по дням недели
            day_names = ['Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота', 'Воскресенье']
            for i, day in enumerate(day_names):
                day_transactions = [t for t in transactions if t.date.weekday() == i]
                if day_transactions:
                    total = sum(t.amount for t in day_transactions)
                    patterns['daily_patterns'][day] = {
                        'total': total,
                        'count': len(day_transactions),
                        'average': total / len(day_transactions) if day_transactions else 0
                    }

            # Анализируем по времени суток
            time_slots = {
                'Утро (6-12)': 0,
                'День (12-18)': 0,
                'Вечер (18-24)': 0,
                'Ночь (0-6)': 0
            }

            for t in transactions:
                hour = t.date.hour
                if 6 <= hour < 12:
                    time_slots['Утро (6-12)'] += t.amount
                elif 12 <= hour < 18:
                    time_slots['День (12-18)'] += t.amount
                elif 18 <= hour < 24:
                    time_slots['Вечер (18-24)'] += t.amount
                else:
                    time_slots['Ночь (0-6)'] += t.amount

            patterns['time_patterns'] = time_slots

            # Поиск регулярных расходов
            recurring = {}
            for t in transactions:
                if t.description:
                    desc_lower = t.description.lower()
                    if desc_lower in recurring:
                        recurring[desc_lower]['count'] += 1
                        recurring[desc_lower]['total'] += t.amount
                        recurring[desc_lower]['dates'].append(t.date)
                    else:
                        recurring[desc_lower] = {
                            'description': t.description,
                            'count': 1,
                            'total': t.amount,
                            'dates': [t.date]
                        }

            # Фильтруем действительно регулярные расходы (минимум 3 раза)
            for desc, data in recurring.items():
                if data['count'] >= 3:
                    # Проверяем регулярность по датам
                    dates = sorted(data['dates'])
                    intervals = []
                    for i in range(1, len(dates)):
                        interval = (dates[i] - dates[i - 1]).days
                        intervals.append(interval)

                    if intervals:
                        avg_interval = sum(intervals) / len(intervals)
                        patterns['recurring_expenses'].append({
                            'description': data['description'],
                            'count': data['count'],
                            'total': data['total'],
                            'average_amount': data['total'] / data['count'],
                            'average_interval_days': avg_interval,
                            'last_date': dates[-1]
                        })

            # Сортируем по общей сумме
            patterns['recurring_expenses'].sort(key=lambda x: x['total'], reverse=True)

            return patterns

        except Exception as e:
            logger.error(f"Ошибка при анализе паттернов: {e}")
            return {'has_enough_data': False, 'error': str(e)}

    async def generate_recommendations(self, analysis: Dict = None) -> List[str]:
        """Генерирует рекомендации на основе анализа"""
        if analysis is None:
            analysis = await self.get_monthly_summary(months_back=3)

        recommendations = []

        # Базовые рекомендации
        if analysis['savings_rate'] < 10:
            recommendations.append("💰 *Увеличьте норму сбережений*: Стремитесь к 20% от дохода")

        if analysis['total_expense'] > analysis['total_income']:
            recommendations.append("📉 *Сократите расходы*: Найдите статьи расходов которые можно уменьшить")

        # Рекомендации по категориям
        if analysis.get('top_categories'):
            for category, amount in analysis['top_categories'][:3]:
                percentage = (amount / analysis['total_expense'] * 100) if analysis['total_expense'] > 0 else 0
                if percentage > 20:
                    recommendations.append(
                        f"🎯 *Оптимизируйте {category.title()}*: Эта категория занимает {percentage:.1f}% расходов")

        # Рекомендации по трендам
        if analysis['trends']['expense_trend'] == 'growing':
            recommendations.append("📈 *Контролируйте рост расходов*: Установите месячные лимиты")

        if analysis['trends']['income_trend'] == 'declining':
            recommendations.append("💼 *Рассмотрите дополнительные доходы*: Фриланс, подработка, инвестиции")

        # Общие рекомендации
        if len(recommendations) < 3:
            recommendations.extend([
                "📊 *Ведите детальный учет*: Записывайте все расходы ежедневно",
                "🎯 *Поставьте финансовую цель*: Это повышает мотивацию",
                "🏦 *Создайте подушку безопасности*: 3-6 месячных расходов на непредвиденные случаи"
            ])

        return recommendations[:5]  # Ограничиваем 5 рекомендациями