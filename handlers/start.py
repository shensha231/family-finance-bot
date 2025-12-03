"""
Обработчики стартовых команд
"""
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from database.db import Database
from bot.keyboards.main import get_main_keyboard

router = Router()

@router.message(Command("about"))
async def cmd_about(message: Message):
    """О команде"""
    about_text = """
🤖 *Family Finance Bot*
*Версия:* 1.0.0

*Описание:*
Бот для управления личным и семейным бюджетом с AI-помощником.

*Возможности:*
• Учет доходов и расходов
• Совместный семейный бюджет
• Финансовые цели
• Аналитика и отчеты
• AI-советы по оптимизации

*Технологии:*
• Python 3.11+
• Aiogram 3.0
• SQLAlchemy
• DeepSeek AI

*Контакты:*
Для поддержки и предложений обращайтесь к разработчику.
"""
    await message.answer(about_text)

@router.message(Command("ping"))
async def cmd_ping(message: Message):
    """Проверка работы бота"""
    await message.answer("🏓 Понг! Бот работает исправно.")

@router.message(F.text == "⚙️ Настройки")
async def cmd_settings(message: Message):
    """Меню настроек"""
    from bot.keyboards.main import get_settings_keyboard
    await message.answer("⚙️ *Настройки бота*", reply_markup=get_settings_keyboard())