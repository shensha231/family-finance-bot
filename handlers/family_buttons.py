# handlers/family_buttons.py
from aiogram import Router, F
from aiogram.types import Message
import logging

logger = logging.getLogger(__name__)
router = Router()

@router.message(F.text == "👥 Участники")
async def family_members(message: Message):
    await message.answer("👥 *Участники семьи*\n\nИспользуйте команду:\n`/family_members`")

@router.message(F.text == "📊 Общий бюджет")
async def family_budget(message: Message):
    await message.answer("📊 *Общий бюджет семьи*\n\nИспользуйте команду:\n`/family_budget`")

@router.message(F.text == "👑 Права доступа")
async def permissions(message: Message):
    await message.answer("👑 *Права доступа*\n\nФункция в разработке...")

@router.message(F.text == "🏠 Создать семью")
async def create_family(message: Message):
    await message.answer("🏠 *Создание семьи*\n\nИспользуйте команду:\n`/create_family НазваниеСемьи`")

@router.message(F.text == "🔗 Присоединиться")
async def join_family(message: Message):
    await message.answer("🔗 *Присоединение к семье*\n\nИспользуйте команду:\n`/join КОД_СЕМЬИ`")