"""
Обработчики для управления правами доступа в семье
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from bot.core.states import FamilyStates
from database.db import Database
import logging

logger = logging.getLogger(__name__)
router = Router()


# Этот файл будет расширяться для управления правами доступа
# Пока содержит базовую структуру

@router.callback_query(F.data == "family_settings")
async def family_settings(callback: CallbackQuery, db: Database, user: dict):
    """Настройки семьи"""
    try:
        families = await db.get_user_families(user.id)

        if not families:
            await callback.answer("❌ У вас нет семьи")
            return

        family = families[0]

        settings_text = f"""
⚙️ *Настройки семьи '{family.name}'*

*Текущие настройки:*
{'🔔 Уведомления: Включены' if family.settings.get('notifications', True) else '🔕 Уведомления: Выключены'}
{'✅ Авто-одобрение транзакций' if not family.settings.get('approval_required', False) else '⏳ Одобрение требуется'}
💰 Лимит авто-одобрения: {family.settings.get('auto_approve_amount', 10000):,.2f} ₽

*Доступные действия:*
1. Включить/выключить уведомления
2. Изменить требование одобрения
3. Установить лимит авто-одобрения
4. Изменить валюту семьи
5. Изменить название семьи

Отправьте номер пункта (1-5):
"""

        await callback.message.edit_text(settings_text)
        await callback.answer()

    except Exception as e:
        logger.error(f"Error showing family settings: {e}")
        await callback.message.edit_text("❌ Произошла ошибка")
        await callback.answer()