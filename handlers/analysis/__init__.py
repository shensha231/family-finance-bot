from aiogram import Router

router = Router()

# Импортируем обработчики анализа
try:
    from .reports import router as reports_router
    router.include_router(reports_router)
except ImportError:
    pass

try:
    from .charts import router as charts_router
    router.include_router(charts_router)
except ImportError:
    pass

try:
    from .statistics import router as statistics_router
    router.include_router(statistics_router)
except ImportError:
    pass

__all__ = ['router']