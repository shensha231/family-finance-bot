# handlers/goals_buttons.py
from aiogram import Router, F
from aiogram.types import Message
import logging

logger = logging.getLogger(__name__)
router = Router()

@router.message(F.text == "🎯 Новую цель")
async def new_goal(message: Message):
    await message.answer("🎯 *Создание цели*\n\nИспользуйте команду:\n`/new_goal`")

@router.message(F.text == "📈 Мои цели")
async def my_goals(message: Message):
    await message.answer("📈 *Мои цели*\n\nИспользуйте команду:\n`/my_goals`")

@router.message(F.text == "💰 Внести средства")
async def add_to_goal(message: Message):
    await message.answer("💰 *Внесение средств в цель*\n\nИспользуйте команду:\n`/goal_add`")

@router.message(F.text == "🏆 Достижения")
async def achievements(message: Message):
    await message.answer("🏆 *Достижения*\n\nФункция в разработке...")