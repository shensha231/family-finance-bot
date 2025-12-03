import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
from sqlalchemy import select, update, delete, func, and_, or_, text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import selectinload
from .models import Base, User, Transaction, Category, Family, FamilyMember, Goal
from config.constants import DEFAULT_CATEGORIES, DEFAULT_CURRENCY
import json

logger = logging.getLogger(__name__)


class Database:
    """Класс для работы с базой данных"""

    def __init__(self, database_url: str):
        self.database_url = database_url
        self.engine = create_async_engine(database_url, echo=False)
        self.async_session = async_sessionmaker(
            self.engine, class_=AsyncSession, expire_on_commit=False
        )

    async def init_db(self):
        """Инициализация базы данных"""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("✅ База данных инициализирована")

    async def close(self):
        """Закрытие соединений"""
        await self.engine.dispose()

    # ===== USER METHODS =====

    async def get_or_create_user(self, telegram_id: int, **kwargs) -> User:
        """Получить или создать пользователя"""
        async with self.async_session() as session:
            # Проверяем существование пользователя
            result = await session.execute(
                select(User).where(User.telegram_id == telegram_id)
            )
            user = result.scalar_one_or_none()

            if not user:
                # Создаем нового пользователя
                user = User(
                    telegram_id=telegram_id,
                    username=kwargs.get('username'),
                    first_name=kwargs.get('first_name'),
                    last_name=kwargs.get('last_name'),
                    language_code=kwargs.get('language_code', 'ru'),
                    currency=kwargs.get('currency', DEFAULT_CURRENCY),
                    settings={
                        "notifications": True,
                        "theme": "light",
                        "ai_assistant": True
                    }
                )
                session.add(user)
                await session.commit()
                await session.refresh(user)

                # Создаем категории по умолчанию
                await self._create_default_categories(session, user.id)

                logger.info(f"✅ Создан новый пользователь: {telegram_id}")
            else:
                # Обновляем информацию о пользователе если нужно
                updated = False
                for key, value in kwargs.items():
                    if hasattr(user, key) and getattr(user, key) != value:
                        setattr(user, key, value)
                        updated = True

                if updated:
                    await session.commit()
                    await session.refresh(user)

            return user

    async def _create_default_categories(self, session: AsyncSession, user_id: int):
        """Создать категории по умолчанию для пользователя"""
        for cat_data in DEFAULT_CATEGORIES:
            category = Category(
                user_id=user_id,
                name=cat_data['name'],
                emoji=cat_data['emoji'],
                category_type=cat_data['type'],
                color=cat_data.get('color', '#808080'),
                is_default=True
            )
            session.add(category)
        await session.commit()

    async def update_user_settings(self, telegram_id: int, settings: Dict) -> bool:
        """Обновить настройки пользователя"""
        async with self.async_session() as session:
            result = await session.execute(
                select(User).where(User.telegram_id == telegram_id)
            )
            user = result.scalar_one_or_none()

            if user:
                user_settings = user.settings or {}
                user_settings.update(settings)
                user.settings = user_settings
                await session.commit()
                return True
            return False

    # ===== TRANSACTION METHODS =====

    async def add_transaction(
            self,
            user_id: int,
            amount: float,
            transaction_type: str,
            category_id: Optional[int] = None,
            description: Optional[str] = None,
            currency: str = DEFAULT_CURRENCY,
            date: Optional[datetime] = None,
            is_recurring: bool = False,
            recurring_frequency: Optional[str] = None,
            tags: Optional[List[str]] = None
    ) -> Transaction:
        """Добавить новую транзакцию"""
        async with self.async_session() as session:
            transaction = Transaction(
                user_id=user_id,
                amount=amount,
                transaction_type=transaction_type,
                category_id=category_id,
                description=description,
                currency=currency,
                date=date or datetime.now(),
                is_recurring=is_recurring,
                recurring_frequency=recurring_frequency,
                tags=tags or []
            )

            session.add(transaction)
            await session.commit()
            await session.refresh(transaction)

            logger.info(f"✅ Добавлена транзакция: {amount} {currency} для user_id={user_id}")
            return transaction

    async def get_user_transactions(
            self,
            user_id: int,
            period: str = "month",
            transaction_type: Optional[str] = None,
            category_id: Optional[int] = None,
            limit: int = 50,
            offset: int = 0
    ) -> List[Transaction]:
        """Получить транзакции пользователя"""
        async with self.async_session() as session:
            query = select(Transaction).where(Transaction.user_id == user_id)

            # Фильтр по типу
            if transaction_type:
                query = query.where(Transaction.transaction_type == transaction_type)

            # Фильтр по категории
            if category_id:
                query = query.where(Transaction.category_id == category_id)

            # Фильтр по периоду
            if period != "all":
                days = self._get_period_days(period)
                if days > 0:
                    start_date = datetime.now() - timedelta(days=days)
                    query = query.where(Transaction.date >= start_date)

            # Сортировка и лимит
            query = query.order_by(Transaction.date.desc()).limit(limit).offset(offset)

            result = await session.execute(query.options(selectinload(Transaction.category)))
            return list(result.scalars().all())

    def _get_period_days(self, period: str) -> int:
        """Получить количество дней для периода"""
        periods = {
            "day": 1,
            "week": 7,
            "month": 30,
            "quarter": 90,
            "year": 365,
            "all": 0
        }
        return periods.get(period, 30)

    async def get_transaction_summary(
            self,
            user_id: int,
            period: str = "month"
    ) -> Dict[str, Any]:
        """Получить сводку по транзакциям"""
        async with self.async_session() as session:
            # Определяем дату начала периода
            start_date = None
            if period != "all":
                days = self._get_period_days(period)
                if days > 0:
                    start_date = datetime.now() - timedelta(days=days)

            # Запрос доходов
            income_query = select(func.sum(Transaction.amount)).where(
                Transaction.user_id == user_id,
                Transaction.transaction_type == "income"
            )

            # Запрос расходов
            expense_query = select(func.sum(Transaction.amount)).where(
                Transaction.user_id == user_id,
                Transaction.transaction_type == "expense"
            )

            if start_date:
                income_query = income_query.where(Transaction.date >= start_date)
                expense_query = expense_query.where(Transaction.date >= start_date)

            income_result = await session.execute(income_query)
            expense_result = await session.execute(expense_query)

            total_income = income_result.scalar() or 0
            total_expense = expense_result.scalar() or 0
            balance = total_income - total_expense

            # Расходы по категориям
            category_query = select(
                Category.name,
                Category.emoji,
                func.sum(Transaction.amount).label("total")
            ).join(
                Transaction, Transaction.category_id == Category.id
            ).where(
                Transaction.user_id == user_id,
                Transaction.transaction_type == "expense"
            )

            if start_date:
                category_query = category_query.where(Transaction.date >= start_date)

            category_query = category_query.group_by(Category.name, Category.emoji)
            category_result = await session.execute(category_query)

            categories = []
            for row in category_result:
                categories.append({
                    "name": row.name,
                    "emoji": row.emoji,
                    "total": row.total or 0,
                    "percentage": (row.total / total_expense * 100) if total_expense > 0 else 0
                })

            return {
                "total_income": total_income,
                "total_expense": total_expense,
                "balance": balance,
                "savings_rate": (balance / total_income * 100) if total_income > 0 else 0,
                "categories": categories,
                "period": period,
                "transaction_count": len(await self.get_user_transactions(user_id, period))
            }

    async def update_transaction(self, transaction_id: int, **kwargs) -> Optional[Transaction]:
        """Обновить транзакцию"""
        async with self.async_session() as session:
            result = await session.execute(
                select(Transaction).where(Transaction.id == transaction_id)
            )
            transaction = result.scalar_one_or_none()

            if transaction:
                for key, value in kwargs.items():
                    if hasattr(transaction, key):
                        setattr(transaction, key, value)

                await session.commit()
                await session.refresh(transaction)

            return transaction

    async def delete_transaction(self, transaction_id: int) -> bool:
        """Удалить транзакцию"""
        async with self.async_session() as session:
            result = await session.execute(
                select(Transaction).where(Transaction.id == transaction_id)
            )
            transaction = result.scalar_one_or_none()

            if transaction:
                await session.delete(transaction)
                await session.commit()
                return True

            return False

    # ===== CATEGORY METHODS =====

    async def get_user_categories(self, user_id: int, category_type: Optional[str] = None) -> List[Category]:
        """Получить категории пользователя"""
        async with self.async_session() as session:
            query = select(Category).where(Category.user_id == user_id)

            if category_type:
                query = query.where(Category.category_type.in_([category_type, "both"]))

            result = await session.execute(query.order_by(Category.name))
            return list(result.scalars().all())

    async def add_category(
            self,
            user_id: int,
            name: str,
            category_type: str,
            emoji: Optional[str] = None,
            parent_id: Optional[int] = None,
            budget_limit: float = 0.0,
            color: Optional[str] = None
    ) -> Category:
        """Добавить новую категорию"""
        async with self.async_session() as session:
            category = Category(
                user_id=user_id,
                name=name,
                category_type=category_type,
                emoji=emoji or "📁",
                parent_id=parent_id,
                budget_limit=budget_limit,
                color=color or "#808080"
            )

            session.add(category)
            await session.commit()
            await session.refresh(category)

            return category

    # ===== FAMILY METHODS =====

    async def create_family(
            self,
            name: str,
            created_by: int,
            currency: str = DEFAULT_CURRENCY
    ) -> Family:
        """Создать новую семью"""
        import random
        import string

        async with self.async_session() as session:
            # Генерируем уникальный код семьи
            while True:
                family_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
                result = await session.execute(
                    select(Family).where(Family.family_code == family_code)
                )
                if not result.scalar_one_or_none():
                    break

            family = Family(
                name=name,
                created_by=created_by,
                family_code=family_code,
                currency=currency,
                settings={
                    "notifications": True,
                    "approval_required": False,
                    "auto_approve_amount": 10000
                }
            )

            session.add(family)
            await session.commit()
            await session.refresh(family)

            # Добавляем создателя как владельца
            await self.add_family_member(family.id, created_by, "owner")

            logger.info(f"✅ Создана новая семья: {name} (код: {family_code})")
            return family

    async def add_family_member(
            self,
            family_id: int,
            user_id: int,
            role: str = "member"
    ) -> FamilyMember:
        """Добавить участника семьи"""
        async with self.async_session() as session:
            # Проверяем, не состоит ли уже пользователь в семье
            result = await session.execute(
                select(FamilyMember).where(
                    and_(
                        FamilyMember.family_id == family_id,
                        FamilyMember.user_id == user_id
                    )
                )
            )
            existing_member = result.scalar_one_or_none()

            if existing_member:
                return existing_member

            member = FamilyMember(
                family_id=family_id,
                user_id=user_id,
                role=role
            )

            session.add(member)
            await session.commit()
            await session.refresh(member)

            return member

    async def get_user_families(self, user_id: int) -> List[Family]:
        """Получить семьи пользователя"""
        async with self.async_session() as session:
            result = await session.execute(
                select(Family)
                .join(FamilyMember)
                .where(FamilyMember.user_id == user_id)
            )
            return list(result.scalars().all())

    # ===== GOAL METHODS =====

    async def add_goal(
            self,
            user_id: int,
            name: str,
            target_amount: float,
            deadline: Optional[datetime] = None,
            currency: str = DEFAULT_CURRENCY,
            category: Optional[str] = None,
            family_id: Optional[int] = None
    ) -> Goal:
        """Добавить новую цель"""
        async with self.async_session() as session:
            goal = Goal(
                user_id=user_id,
                family_id=family_id,
                name=name,
                target_amount=target_amount,
                deadline=deadline,
                currency=currency,
                category=category
            )

            session.add(goal)
            await session.commit()
            await session.refresh(goal)

            return goal

    async def update_goal_progress(self, goal_id: int, amount: float) -> Optional[Goal]:
        """Обновить прогресс цели"""
        async with self.async_session() as session:
            result = await session.execute(select(Goal).where(Goal.id == goal_id))
            goal = result.scalar_one_or_none()

            if goal:
                goal.current_amount += amount

                # Проверяем, достигнута ли цель
                if goal.current_amount >= goal.target_amount and not goal.is_completed:
                    goal.is_completed = True
                    goal.completed_at = datetime.now()

                await session.commit()
                await session.refresh(goal)

            return goal

    async def get_user_goals(self, user_id: int, include_completed: bool = False) -> List[Goal]:
        """Получить цели пользователя"""
        async with self.async_session() as session:
            query = select(Goal).where(Goal.user_id == user_id)

            if not include_completed:
                query = query.where(Goal.is_completed == False)

            result = await session.execute(query.order_by(Goal.deadline))
            return list(result.scalars().all())

    # ===== ANALYTICS METHODS =====

    async def get_financial_forecast(self, user_id: int, months: int = 3) -> Dict[str, Any]:
        """Прогноз финансов на следующие месяцы"""
        async with self.async_session() as session:
            # Получаем средние доходы и расходы за последние 3 месяца
            three_months_ago = datetime.now() - timedelta(days=90)

            avg_income_query = select(func.avg(Transaction.amount)).where(
                Transaction.user_id == user_id,
                Transaction.transaction_type == "income",
                Transaction.date >= three_months_ago
            )

            avg_expense_query = select(func.avg(Transaction.amount)).where(
                Transaction.user_id == user_id,
                Transaction.transaction_type == "expense",
                Transaction.date >= three_months_ago
            )

            avg_income_result = await session.execute(avg_income_query)
            avg_expense_result = await session.execute(avg_expense_query)

            avg_income = avg_income_result.scalar() or 0
            avg_expense = avg_expense_result.scalar() or 0

            # Генерация прогноза
            forecast = []
            current_date = datetime.now()

            for i in range(1, months + 1):
                month = current_date.month + i
                year = current_date.year

                if month > 12:
                    month -= 12
                    year += 1

                forecast_date = current_date.replace(year=year, month=month)
                month_names = ["Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
                               "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"]

                forecast.append({
                    "month": f"{month_names[month - 1]} {year}",
                    "predicted_income": avg_income,
                    "predicted_expense": avg_expense,
                    "predicted_savings": avg_income - avg_expense
                })

            return {
                "forecast": forecast,
                "average_income": avg_income,
                "average_expense": avg_expense,
                "recommendations": self._generate_forecast_recommendations(avg_income, avg_expense)
            }

    def _generate_forecast_recommendations(self, income: float, expense: float) -> List[str]:
        """Генерация рекомендаций на основе прогноза"""
        recommendations = []

        if expense > income * 0.7:
            recommendations.append("💰 Сократите расходы до 70% от дохода")

        if income - expense < income * 0.2:
            recommendations.append("📈 Увеличьте накопления до 20% от дохода")

        if expense < income * 0.5:
            recommendations.append("✅ Отличный баланс! Рассмотрите инвестиции")

        if not recommendations:
            recommendations.append("📊 Ведите учет для получения персонализированных рекомендаций")

        return recommendations