# handlers/transactions/__init__.py
from aiogram import Router

# Создаем роутер для транзакций
router = Router()

# Если есть отдельные файлы с обработчиками, раскомментируйте:
# from .income import router as income_router
# from .expense import router as expense_router
# from .categories import router as categories_router
# from .history import router as history_router

# И включите их:
# router.include_router(income_router)
# router.include_router(expense_router)
# router.include_router(categories_router)
# router.include_router(history_router)

__all__ = ['router']