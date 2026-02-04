import logging
import importlib
from aiogram import Router

# Инициализация логгера
logger = logging.getLogger(__name__)


def get_all_routers():
    """Получить все роутеры из всех модулей"""
    routers = []

    logger.info("🔄 Сборка всех роутеров...")

    # СПИСОК ВСЕХ ОБРАБОТЧИКОВ (от простых к сложным)
    handler_files = [
        # Основные роутеры
        "start",
        "simple_ai",
        "transactions_handlers",
        "family_handlers",
        "goals_handlers",
        "analytics_handlers",
        "ai_advice_handlers",
        "settings_handlers",

        # Дополнительные (если есть)
        "buttons",
        "all_buttons",
        "transactions_fsm",
        "family_buttons",
        "goals_buttons",
        "transactions_buttons",
        "working_ai"
    ]

    # Загружаем роутеры из списка
    for module_name in handler_files:
        try:
            module = importlib.import_module(f".{module_name}", package="handlers")
            if hasattr(module, 'router'):
                routers.append(module.router)
                logger.info(f"✅ Роутер '{module_name}' успешно загружен")
            elif hasattr(module, 'start_router'):
                routers.append(module.start_router)
                logger.info(f"✅ Роутер '{module_name}' (как start_router) загружен")
            else:
                logger.debug(f"⚠️ Модуль '{module_name}' не содержит router или start_router")
        except ImportError as e:
            logger.debug(f"⚠️ Модуль '{module_name}' не найден: {e}")
        except Exception as e:
            logger.error(f"❌ Ошибка при загрузке модуля '{module_name}': {e}")

    # Пытаемся загрузить роутеры из подпапок
    subfolders = [
        "transactions",
        "family",
        "goals",
        "analysis",
        "calculators",
        "formulas",
        "simulator",
        "project",
        "advice",
        "ai"
    ]

    for folder in subfolders:
        try:
            module = importlib.import_module(f".{folder}", package="handlers")
            if hasattr(module, 'router'):
                routers.append(module.router)
                logger.info(f"✅ Роутер из папки '{folder}' добавлен")
        except ImportError:
            pass  # Игнорируем если нет модуля
        except Exception as e:
            logger.debug(f"⚠️ Ошибка при загрузке папки '{folder}': {e}")

    logger.info(f"📦 Всего загружено {len(routers)} роутеров")

    # Если нет роутеров вообще - создаем минимальный
    if not routers:
        logger.warning("⚠️ Не загружено ни одного роутера!")
        minimal_router = Router()
        routers.append(minimal_router)

    return routers


# Для обратной совместимости
def register_all_handlers(dp):
    """Старая функция регистрации хендлеров"""
    for router in get_all_routers():
        dp.include_router(router)
    logger.info("🎉 Все хендлеры зарегистрированы")


# Экспортируем основные функции
__all__ = ['get_all_routers', 'register_all_handlers']

# Пытаемся экспортировать конкретные роутеры для удобства
try:
    from .start import router as start_router

    __all__.append('start_router')
except ImportError:
    pass

try:
    from .simple_ai import router as simple_ai_router

    __all__.append('simple_ai_router')
except ImportError:
    pass