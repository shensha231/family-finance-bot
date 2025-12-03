"""
Обработчики для семейного бюджета
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from bot.core.states import FamilyStates
from database.db import Database
from utils.formatters import format_amount
import logging

logger = logging.getLogger(__name__)
router = Router()


@router.message(F.text == "📊 Общий бюджет")
async def cmd_family_budget(message: Message, db: Database, user: dict):
    """Показать семейный бюджет"""
    try:
        families = await db.get_user_families(user.id)

        if not families:
            await message.answer(
                "👨‍👩‍👧‍👦 *У вас еще нет семьи*\n\n"
                "Создайте семью, чтобы вести общий бюджет."
            )
            return

        family = families[0]

        # Здесь будет логика для расчета общего бюджета семьи
        # Пока просто показываем информацию о семье

        budget_text = f"""
👨‍👩‍👧‍👦 *Семейный бюджет: {family.name}*

💼 *Информация о семье:*
👥 Участников: {await _get_family_member_count(db, family.id)}
💰 Общий бюджет: {format_amount(family.total_budget, family.currency)}
🏦 Валюта: {family.currency}
🔑 Код семьи: `{family.family_code}`

⚙️ *Настройки семьи:*
{'🔔 Уведомления: Включены' if family.settings.get('notifications', True) else '🔕 Уведомления: Выключены'}
{'✅ Авто-одобрение транзакций' if not family.settings.get('approval_required', False) else '⏳ Одобрение требуется'}
"""

        await message.answer(budget_text)

    except Exception as e:
        logger.error(f"Error showing family budget: {e}")
        await message.answer("❌ Произошла ошибка при загрузке бюджета")


async def _get_family_member_count(db: Database, family_id: int) -> int:
    """Получить количество участников семьи"""
    members = await db.get_family_members(family_id)
    return len(members) if members else 0


@router.message(F.text == "👑 Права доступа")
async def cmd_family_permissions(message: Message, db: Database, user: dict):
    """Показать права доступа в семье"""
    try:
        families = await db.get_user_families(user.id)

        if not families:
            await message.answer("❌ У вас нет семьи")
            return

        family = families[0]

        # Получаем информацию о текущем пользователе в семье
        from sqlalchemy import select
        from database.models import FamilyMember

        async with db.async_session() as session:
            result = await session.execute(
                select(FamilyMember).where(
                    FamilyMember.family_id == family.id,
                    FamilyMember.user_id == user.id
                )
            )
            member = result.scalar_one_or_none()

            if not member:
                await message.answer("❌ Вы не состоите в этой семье")
                return

            permissions_text = f"""
👑 *Ваши права доступа в семье '{family.name}'*

🎭 *Ваша роль:* {member.role}

📋 *Доступные действия:*
"""

            # Права в зависимости от роли
            if member.role == "owner":
                permissions_text += """
✅ Добавлять участников
✅ Удалять участников
✅ Изменять роли
✅ Устанавливать бюджет
✅ Управлять настройками
✅ Просматривать все транзакции
"""
            elif member.role == "admin":
                permissions_text += """
✅ Добавлять участников
❌ Удалять участников
✅ Изменять роли (кроме owner)
✅ Устанавливать бюджет
❌ Управлять настройками
✅ Просматривать все транзакции
"""
            else:  # member
                permissions_text += """
❌ Добавлять участников
❌ Удалять участников
❌ Изменять роли
❌ Устанавливать бюджет
❌ Управлять настройками
✅ Просматривать свои транзакции
"""

            await message.answer(permissions_text)

    except Exception as e:
        logger.error(f"Error showing permissions: {e}")
        await message.answer("❌ Произошла ошибка при загрузке прав доступа")