# handlers/transactions_buttons.py
from aiogram import Router, F
from aiogram.types import Message
import logging

logger = logging.getLogger(__name__)
router = Router()

@router.message(F.text == "💵 Добавить доход")
async def add_income(message: Message):
    await message.answer("💰 *Добавление дохода*\n\nПерейдите в /add или используйте команду:\n`/add_income 10000 зарплата`")

@router.message(F.text == "💸 Добавить расход")
async def add_expense(message: Message):
    await message.answer("💳 *Добавление расхода*\n\nПерейдите в /add или используйте команду:\n`/add_expense 500 продукты`")

@router.message(F.text == "📋 История операций")
async def history(message: Message):
    await message.answer("📜 *История транзакций*\n\nИспользуйте команду:\n`/history` или `/history month`")

@router.message(F.text == "📂 Категории")
async def categories(message: Message):
    await message.answer("🏷️ *Управление категориями*\n\nИспользуйте команды:\n`/categories` - список категорий\n`/add_category Еда` - добавить категорию")

@router.message(F.text == "🔄 Регулярные платежи")
async def recurring(message: Message):
    await message.answer("🔄 *Регулярные платежи*\n\nФункция в разработке...")