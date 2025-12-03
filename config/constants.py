"""
Константы бота для управления семейным бюджетом
"""

# Основные константы
BOT_NAME = "Family Finance Bot"
BOT_VERSION = "1.0.0"

# Ограничения
MAX_FAMILY_MEMBERS = 10
MAX_TRANSACTIONS_PER_DAY = 100
MAX_CATEGORIES = 30
MAX_GOALS = 20
MAX_RECURRING_TRANSACTIONS = 15

# Финансовые настройки
DEFAULT_CURRENCY = "RUB"
SUPPORTED_CURRENCIES = ["RUB", "USD", "EUR", "KZT", "BYN"]
CURRENCY_SYMBOLS = {
    "RUB": "₽",
    "USD": "$",
    "EUR": "€",
    "KZT": "₸",
    "BYN": "Br"
}

# Категории по умолчанию - УБРАЛИ ID для совместимости с SQLAlchemy
DEFAULT_CATEGORIES = [
    # Расходы
    {"name": "🍞 Продукты", "category_type": "expense", "emoji": "🍞", "color": "#FF6B6B"},
    {"name": "🏠 Жилье", "category_type": "expense", "emoji": "🏠", "color": "#4ECDC4"},
    {"name": "🚗 Транспорт", "category_type": "expense", "emoji": "🚗", "color": "#45B7D1"},
    {"name": "📱 Связь", "category_type": "expense", "emoji": "📱", "color": "#96CEB4"},
    {"name": "🎮 Развлечения", "category_type": "expense", "emoji": "🎮", "color": "#FFEAA7"},
    {"name": "👗 Одежда", "category_type": "expense", "emoji": "👗", "color": "#DDA0DD"},
    {"name": "💊 Здоровье", "category_type": "expense", "emoji": "💊", "color": "#98D8C8"},
    {"name": "🎓 Образование", "category_type": "expense", "emoji": "🎓", "color": "#F7DC6F"},
    {"name": "✈️ Путешествия", "category_type": "expense", "emoji": "✈️", "color": "#BB8FCE"},
    {"name": "📊 Накопления", "category_type": "expense", "emoji": "📊", "color": "#85C1E9"},
    {"name": "🎁 Подарки", "category_type": "expense", "emoji": "🎁", "color": "#FFA07A"},
    {"name": "💼 Бизнес", "category_type": "expense", "emoji": "💼", "color": "#20B2AA"},

    # Доходы
    {"name": "💵 Зарплата", "category_type": "income", "emoji": "💵", "color": "#32CD32"},
    {"name": "💰 Фриланс", "category_type": "income", "emoji": "💰", "color": "#9ACD32"},
    {"name": "📈 Инвестиции", "category_type": "income", "emoji": "📈", "color": "#00FA9A"},
    {"name": "🎯 Другое", "category_type": "both", "emoji": "🎯", "color": "#D3D3D3"}
]

# Периоды для отчетов (используются в database/db.py)
PERIODS = {
    "day": {"name": "День", "days": 1},
    "week": {"name": "Неделя", "days": 7},
    "month": {"name": "Месяц", "days": 30},
    "quarter": {"name": "Квартал", "days": 90},
    "year": {"name": "Год", "days": 365},
    "all": {"name": "Все время", "days": 0}
}

# Цвета для графиков
CHART_COLORS = [
    "#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", "#FFEAA7",
    "#DDA0DD", "#98D8C8", "#F7DC6F", "#BB8FCE", "#85C1E9",
    "#FFA07A", "#20B2AA", "#32CD32", "#9ACD32", "#00FA9A"
]

# Emoji для различных статусов
EMOJIS = {
    "income": "💵",
    "expense": "💸",
    "savings": "💰",
    "goal": "🎯",
    "family": "👨‍👩‍👧‍👦",
    "report": "📊",
    "chart": "📈",
    "settings": "⚙️",
    "success": "✅",
    "error": "❌",
    "warning": "⚠️",
    "info": "ℹ️",
    "calendar": "📅",
    "clock": "⏰",
    "add": "➕",
    "delete": "🗑️",
    "edit": "✏️",
    "back": "◀️",
    "forward": "▶️",
    "up": "⬆️",
    "down": "⬇️",
    "check": "✅",
    "cancel": "❌",
    "question": "❓",
    "lightning": "⚡",
    "star": "⭐",
    "heart": "❤️",
    "fire": "🔥",
    "trophy": "🏆",
    "medal": "🎖️",
    "bell": "🔔",
    "lock": "🔒",
    "unlock": "🔓",
    "search": "🔍",
    "filter": "🔧",
    "download": "📥",
    "upload": "📤",
    "share": "↗️",
    "copy": "📋",
    "paste": "📝",
    "refresh": "🔄",
    "home": "🏠",
    "user": "👤",
    "users": "👥",
    "money_bag": "💰",
    "credit_card": "💳",
    "receipt": "🧾",
    "calculator": "🧮",
    "bank": "🏦",
    "wallet": "👛",
    "coins": "🪙",
    "chart_increasing": "📈",
    "chart_decreasing": "📉",
    "dollar": "💲",
    "euro": "💶",
    "pound": "💷",
    "yen": "💴",
    "ruble": "₽"
}

# AI настройки
AI_SERVICE = "deepseek"
AI_MAX_TOKENS = 1000
AI_TEMPERATURE = 0.7

# Сообщения по умолчанию
DEFAULT_MESSAGES = {
    "welcome": "👋 Добро пожаловать в Family Finance Bot!\n\nЯ помогу вам управлять семейным бюджетом, отслеживать расходы и доходы, а также достигать финансовых целей.\n\nВыберите действие из меню ниже:",
    "help": "📖 <b>Справка по боту</b>\n\n"
           "Основные команды:\n"
           "• /start - Запустить бота\n"
           "• /help - Показать справку\n"
           "• /menu - Главное меню\n"
           "• /family - Управление семьей\n\n"
           "<b>Основные функции:</b>\n"
           "• 📝 Добавление расходов и доходов\n"
           "• 📊 Отчеты и аналитика\n"
           "• 👨‍👩‍👧‍👦 Совместный бюджет семьи\n"
           "• 🎯 Финансовые цели\n"
           "• ⚙️ Настройки и категории",
    "error": "❌ Произошла ошибка. Пожалуйста, попробуйте еще раз.",
    "not_implemented": "🛠️ Эта функция находится в разработке.",
    "no_data": "📭 Данные отсутствуют.",
    "success": "✅ Операция выполнена успешно!",
    "cancel": "❌ Операция отменена."
}

# Настройки пагинации
ITEMS_PER_PAGE = 10
MAX_PAGES = 20

# Коды ответов
RESPONSE_CODES = {
    "SUCCESS": 200,
    "CREATED": 201,
    "BAD_REQUEST": 400,
    "UNAUTHORIZED": 401,
    "FORBIDDEN": 403,
    "NOT_FOUND": 404,
    "CONFLICT": 409,
    "INTERNAL_ERROR": 500
}