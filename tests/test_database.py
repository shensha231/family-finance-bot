"""
Тесты для базы данных
"""
import pytest
import asyncio
from database.db import Database
from config.settings import settings


@pytest.mark.asyncio
async def test_database_connection():
    """Тест подключения к базе данных"""
    db = Database("sqlite+aiosqlite:///:memory:")
    await db.init_db()

    # Проверяем что база создана
    assert db.engine is not None

    await db.close()


def test_sample():
    """Пример теста"""
    assert True