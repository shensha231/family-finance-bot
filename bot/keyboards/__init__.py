# keyboards/__init__.py
import logging
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder

logger = logging.getLogger(__name__)

# Ленивые импорты - загружаем только при первом использовании
_imported_functions = {}


def _lazy_import(module_name, func_name):
    """Ленивый импорт функции"""
    if (module_name, func_name) not in _imported_functions:
        try:
            module = __import__(f"keyboards.{module_name}", fromlist=[func_name])
            _imported_functions[(module_name, func_name)] = getattr(module, func_name)
        except (ImportError, AttributeError) as e:
            logger.debug(f"⚠️ Не удалось импортировать {module_name}.{func_name}: {e}")
            _imported_functions[(module_name, func_name)] = None
    return _imported_functions[(module_name, func_name)]


# ========== ОПТИМИЗИРОВАННЫЕ ФУНКЦИИ КЛАВИАТУР ==========

def get_main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Главное меню бота"""
    func = _lazy_import("main", "get_main_keyboard")
    if func:
        return func()

    # Дефолтная клавиатура
    builder = ReplyKeyboardBuilder()
    buttons = ["💼 Транзакции", "👨‍👩‍👧‍👦 Семья", "🎯 Цели", "📊 Аналитика", "🤖 AI Советы", "⚙️ Настройки"]
    for button in buttons:
        builder.add(KeyboardButton(text=button))
    builder.adjust(2, 2, 2)
    return builder.as_markup(resize_keyboard=True)


def get_transactions_menu_keyboard() -> ReplyKeyboardMarkup:
    """Меню транзакций"""
    func = _lazy_import("main", "get_transactions_keyboard")
    if func:
        return func()

    builder = ReplyKeyboardBuilder()
    buttons = ["💵 Добавить доход", "💸 Добавить расход", "📋 История операций", "🔄 Регулярные платежи", "📂 Категории",
               "⬅️ Назад"]
    for button in buttons:
        builder.add(KeyboardButton(text=button))
    builder.adjust(2, 2, 1, 1)
    return builder.as_markup(resize_keyboard=True)


def get_family_menu_keyboard() -> ReplyKeyboardMarkup:
    """Меню семьи"""
    func = _lazy_import("main", "get_family_keyboard")
    if func:
        return func()

    builder = ReplyKeyboardBuilder()
    buttons = ["👥 Участники", "💰 Общий бюджет", "🔐 Права доступа", "🏠 Создать семью", "➕ Присоединиться", "⬅️ Назад"]
    for button in buttons:
        builder.add(KeyboardButton(text=button))
    builder.adjust(2, 2, 2)
    return builder.as_markup(resize_keyboard=True)


def get_goals_menu_keyboard() -> ReplyKeyboardMarkup:
    """Меню целей"""
    func = _lazy_import("main", "get_goals_keyboard")
    if func:
        return func()

    builder = ReplyKeyboardBuilder()
    buttons = ["🎯 Новая цель", "💳 Внести средства", "📋 Мои цели", "🏆 Достижения", "⬅️ Назад"]
    for button in buttons:
        builder.add(KeyboardButton(text=button))
    builder.adjust(2, 2, 1)
    return builder.as_markup(resize_keyboard=True)


def get_analytics_menu_keyboard() -> ReplyKeyboardMarkup:
    """Меню аналитики"""
    func = _lazy_import("main", "get_analysis_keyboard")
    if func:
        return func()

    builder = ReplyKeyboardBuilder()
    buttons = ["📅 Отчет за месяц", "📈 Статистика", "📊 Графики", "🔮 Прогноз", "📤 Экспорт", "⬅️ Назад"]
    for button in buttons:
        builder.add(KeyboardButton(text=button))
    builder.adjust(2, 2, 2)
    return builder.as_markup(resize_keyboard=True)


def get_ai_advice_menu_keyboard() -> ReplyKeyboardMarkup:
    """Меню AI советов"""
    func = _lazy_import("main", "get_ai_keyboard")
    if func:
        return func()

    builder = ReplyKeyboardBuilder()
    buttons = ["💡 Получить совет", "🔍 Проанализировать", "🎯 Помощь с целями", "⚡ Оптимизировать", "❓ Задать вопрос",
               "⬅️ Назад"]
    for button in buttons:
        builder.add(KeyboardButton(text=button))
    builder.adjust(2, 2, 2)
    return builder.as_markup(resize_keyboard=True)


def get_settings_menu_keyboard() -> ReplyKeyboardMarkup:
    """Меню настроек"""
    func = _lazy_import("main", "get_settings_keyboard")
    if func:
        return func()

    builder = ReplyKeyboardBuilder()
    buttons = ["💰 Валюта", "🔔 Уведомления", "🎨 Тема", "📊 Лимиты", "🗑️ Очистить данные", "⬅️ Назад"]
    for button in buttons:
        builder.add(KeyboardButton(text=button))
    builder.adjust(2, 2, 2)
    return builder.as_markup(resize_keyboard=True)


# ========== ЭКСПОРТ ТОЛЬКО ОСНОВНЫХ ФУНКЦИЙ ==========

__all__ = [
    'get_main_menu_keyboard',
    'get_transactions_menu_keyboard',
    'get_family_menu_keyboard',
    'get_goals_menu_keyboard',
    'get_analytics_menu_keyboard',
    'get_ai_advice_menu_keyboard',
    'get_settings_menu_keyboard'
]

logger.info("✅ Клавиатуры оптимизированы для быстрой работы")