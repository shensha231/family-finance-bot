# bot/core/middlewares.py
from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession
from database.db import Database


class DatabaseMiddleware(BaseMiddleware):
    """Middleware для предоставления доступа к базе данных"""

    def __init__(self, db: Database):
        super().__init__()
        self.db = db

    async def __call__(
            self,
            handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
            event: Message,
            data: Dict[str, Any]
    ) -> Any:
        # Предоставляем доступ к сессии БД
        async with self.db.async_session() as session:
            data['db_session'] = session
            data['db'] = self.db

            # Получаем или создаем пользователя
            if hasattr(event, 'from_user'):
                user = await self.db.get_or_create_user(
                    telegram_id=event.from_user.id,
                    username=event.from_user.username,
                    first_name=event.from_user.first_name,
                    last_name=event.from_user.last_name,
                    language_code=event.from_user.language_code
                )
                data['user'] = user
                data['user_id'] = user.id

            return await handler(event, data)


class ThrottlingMiddleware(BaseMiddleware):
    """Middleware для защиты от флуда"""

    def __init__(self, rate_limit: float = 0.5):
        super().__init__()
        self.rate_limit = rate_limit
        self.last_time = {}

    async def __call__(
            self,
            handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
            event: Message,
            data: Dict[str, Any]
    ) -> Any:
        user_id = event.from_user.id if hasattr(event, 'from_user') else None

        if user_id:
            import time
            current_time = time.time()

            if user_id in self.last_time:
                time_passed = current_time - self.last_time[user_id]
                if time_passed < self.rate_limit:
                    # Слишком быстро, игнорируем запрос
                    return

            self.last_time[user_id] = current_time

        return await handler(event, data)


class UserDataMiddleware(BaseMiddleware):
    """Middleware для предоставления данных пользователя"""

    async def __call__(
            self,
            handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
            event: Message,
            data: Dict[str, Any]
    ) -> Any:
        # Добавляем базовые данные пользователя
        if hasattr(event, 'from_user'):
            data['user_data'] = {
                'id': event.from_user.id,
                'username': event.from_user.username,
                'first_name': event.from_user.first_name,
                'last_name': event.from_user.last_name,
                'language_code': event.from_user.language_code
            }

        return await handler(event, data)


# Функция для получения сессии БД (добавляем её!)
async def get_db_session(event) -> AsyncSession:
    """Получает сессию БД из данных события"""
    from aiogram.types import Message, CallbackQuery

    if isinstance(event, (Message, CallbackQuery)):
        # Пытаемся получить из контекста
        if hasattr(event, 'middleware_data'):
            return event.middleware_data.get('db_session')

        # Или из data (для хендлеров)
        if hasattr(event, '_data'):
            return event._data.get('db_session')

    return None