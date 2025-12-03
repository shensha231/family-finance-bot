from aiogram import Dispatcher

# Импортируем регистраторы хендлеров из папок
from .start import register_start_handlers
from .transactions_fsm import register_transaction_handlers
from .buttons import register_button_handlers  # если у вас есть такой файл
from .all_buttons import register_all_button_handlers  # если есть
from .ai import register_ai_handlers  # ИМПОРТИРУЕМ AI!


def register_all_handlers(dp: Dispatcher):
    """Регистрация всех хендлеров"""
    register_start_handlers(dp)
    register_transaction_handlers(dp)

    # Регистрируем обработчики кнопок
    if 'register_button_handlers' in locals():
        register_button_handlers(dp)
    if 'register_all_button_handlers' in locals():
        register_all_button_handlers(dp)

    # Регистрируем AI обработчики
    register_ai_handlers(dp)