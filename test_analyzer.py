# test_analyzer.py
import asyncio
import sys
from pathlib import Path

# Добавляем путь к проекту
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config.settings import settings
from services.finance_analyzer import FinanceAnalyzer


async def test_analyzer():
    # Создаем тестовое соединение с БД
    engine = create_async_engine(settings.DATABASE_URL)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        # Создаем анализатор для тестового пользователя (ID=1)
        analyzer = FinanceAnalyzer(session, user_id=1)

        # Тестируем основные методы
        print("🧪 Тестирование FinanceAnalyzer...")

        # 1. Получаем месячную сводку
        summary = await analyzer.get_monthly_summary(months_back=3)
        print(f"✅ Сводка: {len(summary['months'])} месяцев данных")
        print(f"   Доходы: {summary['total_income']:,.0f}₽")
        print(f"   Расходы: {summary['total_expense']:,.0f}₽")
        print(f"   Норма сбережений: {summary['savings_rate']:.1f}%")

        # 2. Получаем разбивку по категориям
        breakdown = await analyzer.get_category_breakdown()
        print(f"✅ Разбивка по категориям: {len(breakdown)} категорий")

        # 3. Получаем статистику
        stats = await analyzer.get_user_statistics()
        print(f"✅ Статистика: {stats.get('total_transactions', 0)} транзакций")

        # 4. Генерируем рекомендации
        recommendations = await analyzer.generate_recommendations(summary)
        print(f"✅ Рекомендации: {len(recommendations)} советов")
        for i, rec in enumerate(recommendations, 1):
            print(f"   {i}. {rec}")

        print("\n🎉 Все тесты пройдены!")


if __name__ == "__main__":
    asyncio.run(test_analyzer())