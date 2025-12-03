handler_files = [
    "working_ai",  # ← ДОБАВЬТЕ ЭТО ПЕРВЫМ!
    # остальные файлы...
]

logger = logging.getLogger(__name__)


def get_all_routers():
    """Получить все роутеры из всех модулей"""
    routers = []

    logger.info("🔄 Сборка всех роутеров...")

    # СПИСОК ВСЕХ НАШИХ ОБРАБОТЧИКОВ
    handler_files = [
        "transactions_handlers",  # Транзакции
        "family_handlers",  # Семья
        "goals_handlers",  # Цели
        "analytics_handlers",  # Аналитика
        "settings_handlers",  # Настройки
        # Старые файлы (для совместимости)
        "start",
        "buttons",
        "all_buttons",
        "transactions_fsm",
        "family_buttons",
        "goals_buttons",
        "transactions_buttons"
    ]

    # ПЕРВЫМ ДЕЛОМ пробуем загрузить simple_ai (он точно должен работать)
    logger.info("🎯 Пытаюсь загрузить AI обработчики...")

    # Попытка 1: simple_ai.py (самый надежный)
    try:
        module = importlib.import_module(".simple_ai", package="handlers")
        if hasattr(module, 'router'):
            routers.append(module.router)
            logger.info("✅ AI обработчик 'simple_ai' загружен успешно!")
        else:
            logger.warning("⚠️ Модуль simple_ai не содержит router")
    except ImportError as e:
        logger.warning(f"⚠️ Модуль simple_ai не найден: {e}")
    except Exception as e:
        logger.error(f"❌ Ошибка при загрузке simple_ai: {e}")

    # Попытка 2: ai_advice_handlers.py (основной)
    try:
        module = importlib.import_module(".ai_advice_handlers", package="handlers")
        if hasattr(module, 'router'):
            routers.append(module.router)
            logger.info("✅ AI обработчик 'ai_advice_handlers' загружен успешно!")
        else:
            logger.warning("⚠️ Модуль ai_advice_handlers не содержит router")
    except ImportError as e:
        logger.warning(f"⚠️ Модуль ai_advice_handlers не найден: {e}")
    except Exception as e:
        logger.error(f"❌ Ошибка при загрузке ai_advice_handlers: {e}")

    # Загружаем все остальные роутеры из списка
    for module_name in handler_files:
        try:
            module = importlib.import_module(f".{module_name}", package="handlers")
            if hasattr(module, 'router'):
                routers.append(module.router)
                logger.info(f"✅ Роутер '{module_name}' успешно загружен")
            else:
                logger.debug(f"⚠️ Модуль '{module_name}' не содержит router")
        except ImportError as e:
            logger.debug(f"⚠️ Модуль '{module_name}' не найден: {e}")
        except Exception as e:
            logger.error(f"❌ Ошибка при загрузке модуля '{module_name}': {e}")

    # Пытаемся импортировать дополнительные роутеры
    additional_routers = [
        "ai",  # Старый AI роутер если есть
    ]

    for router_name in additional_routers:
        try:
            module = importlib.import_module(f".{router_name}", package="handlers")
            if hasattr(module, 'router'):
                routers.append(module.router)
                logger.info(f"✅ Дополнительный роутер '{router_name}' добавлен")
        except ImportError:
            pass
        except Exception as e:
            logger.error(f"❌ Ошибка при загрузке роутера '{router_name}': {e}")

    # Пытаемся импортировать из подпапок (для совместимости)
    subfolders = [
        "transactions",
        "family",
        "goals",
        "analysis",
        "calculators",
        "formulas",
        "simulator",
        "project",
        "advice"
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
            logger.error(f"❌ Ошибка при загрузке папки '{folder}': {e}")

    # Проверяем наличие AI роутеров
    ai_routers_count = 0
    for router in routers:
        router_name = router.__class__.__name__.lower()
        if 'ai' in router_name or 'advice' in router_name:
            ai_routers_count += 1

    if ai_routers_count == 0:
        logger.warning("⚠️ AI роутеры НЕ загружены! Создаю простой резервный...")
        # Создаем простой резервный AI роутер
        backup_ai_router = Router()

        @backup_ai_router.message(lambda msg: "ai" in msg.text.lower() or "🤖" in msg.text)
        async def backup_ai_handler(message):
            await message.answer(
                "🤖 *AI помощник (резервная версия)*\n\n"
                "AI временно недоступен.\n\n"
                "Для настройки:\n"
                "1. Убедитесь что в .env есть DEEPSEEK_API_KEY\n"
                "2. Проверьте версию openai==1.12.0\n"
                "3. Перезапустите бота\n\n"
                "Команда: /ai_test"
            )

        routers.append(backup_ai_router)
        logger.info("✅ Резервный AI роутер создан")
    else:
        logger.info(f"✅ Найдено {ai_routers_count} AI роутеров")

    logger.info(f"📦 Всего загружено {len(routers)} роутеров")

    # Проверяем, есть ли роутеры вообще
    if not routers:
        logger.warning("⚠️ Не загружено ни одного роутера! Проверьте структуру папок.")
        # Создаем минимальный роутер
        minimal_router = Router()

        @minimal_router.message()
        async def fallback_handler(message):
            await message.answer("Бот запущен, но обработчики не загружены. Проверьте логи.")

        routers.append(minimal_router)

    return routers


# Для обратной совместимости
def register_all_handlers(dp):
    """Старая функция регистрации хендлеров"""
    for router in get_all_routers():
        dp.include_router(router)
    logger.info("🎉 Все хендлеры зарегистрированы через get_all_routers()")


# Экспортируем отдельно каждый роутер для удобства
__all__ = ['get_all_routers', 'register_all_handlers']

# Попытка экспортировать конкретные роутеры если они существуют
try:
    from .transactions_handlers import router as transactions_router

    __all__.append('transactions_router')
except ImportError:
    pass

try:
    from .family_handlers import router as family_router

    __all__.append('family_router')
except ImportError:
    pass

try:
    from .goals_handlers import router as goals_router

    __all__.append('goals_router')
except ImportError:
    pass

try:
    from .analytics_handlers import router as analytics_router

    __all__.append('analytics_router')
except ImportError:
    pass

try:
    from .ai_advice_handlers import router as ai_advice_router

    __all__.append('ai_advice_router')
except ImportError:
    pass

try:
    from .simple_ai import router as simple_ai_router

    __all__.append('simple_ai_router')
    logger.info("✅ simple_ai_router доступен для импорта")
except ImportError:
    pass

try:
    from .settings_handlers import router as settings_router

    __all__.append('settings_router')
except ImportError:
    pass

# Экспорт базовых обработчиков для главного меню
try:
    from .start import router as start_router

    __all__.append('start_router')
except ImportError:
    pass


# Создаем простую проверочную функцию
def check_ai_status():
    """Проверяет статус AI"""
    try:
        from config.settings import settings
        has_api_key = bool(settings.DEEPSEEK_API_KEY)

        try:
            from services.ai_advisor import ai_advisor
            ai_enabled = ai_advisor.enabled
        except:
            ai_enabled = False

        return {
            "has_api_key": has_api_key,
            "ai_enabled": ai_enabled,
            "api_key_preview": settings.DEEPSEEK_API_KEY[:10] + "..." if settings.DEEPSEEK_API_KEY else "Нет"
        }
    except:
        return {"error": "Не удалось проверить статус"}


__all__.append('check_ai_status')