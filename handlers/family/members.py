"""
Обработчики для управления участниками семьи
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from database.db import Database
import logging
from typing import List

logger = logging.getLogger(__name__)
router = Router()

# FSM для управления участниками
class FamilyMembersStates(StatesGroup):
    waiting_for_invite = State()
    managing_member = State()
    changing_role = State()


@router.message(Command("family_members"))
@router.message(F.text == "👥 Участники")
async def cmd_family_members(message: Message, db: Database, user: dict):
    """Показать участников семьи"""
    try:
        # Получаем семью пользователя
        family = await db.get_user_family(user.id)

        if not family:
            await message.answer(
                "❌ Вы не состоите в семье.\n\n"
                "Создайте семью или присоединитесь к существующей."
            )
            return

        # Получаем всех участников семьи
        members = await db.get_family_members(family.id)

        if not members:
            await message.answer("❌ В семье нет участников")
            return

        # Создаем клавиатуру для управления участниками
        builder = InlineKeyboardBuilder()

        for member in members:
            role_emoji = {
                'owner': '👑',
                'admin': '⚡',
                'member': '👤'
            }.get(member.role, '👤')

            builder.add(InlineKeyboardButton(
                text=f"{role_emoji} {member.user.first_name}",
                callback_data=f"member_{member.user_id}"
            ))

        builder.add(InlineKeyboardButton(
            text="➕ Пригласить",
            callback_data="invite_member"
        ))

        builder.add(InlineKeyboardButton(
            text="🔙 Назад",
            callback_data="family_back"
        ))

        builder.adjust(1)

        # Формируем сообщение
        members_text = "👨‍👩‍👧‍👦 *Участники семьи:*\n\n"

        for member in members:
            role_text = {
                'owner': 'Владелец',
                'admin': 'Администратор',
                'member': 'Участник'
            }.get(member.role, 'Участник')

            members_text += f"• {member.user.first_name}"
            if member.user.username:
                members_text += f" (@{member.user.username})"
            members_text += f" — {role_text}\n"

        await message.answer(
            members_text,
            reply_markup=builder.as_markup()
        )

    except Exception as e:
        logger.error(f"Error showing family members: {e}")
        await message.answer("❌ Произошла ошибка при загрузке участников")


@router.callback_query(F.data == "invite_member")
async def invite_member(callback: CallbackQuery, state: FSMContext, db: Database, user: dict):
    """Пригласить нового участника"""
    try:
        family = await db.get_user_family(user.id)

        if not family:
            await callback.message.answer("❌ Вы не состоите в семье")
            await callback.answer()
            return

        # Проверяем права
        member = await db.get_family_member(user.id, family.id)
        if member.role not in ['owner', 'admin']:
            await callback.message.answer("❌ Только владелец и администраторы могут приглашать")
            await callback.answer()
            return

        await state.set_state(FamilyMembersStates.waiting_for_invite)

        await callback.message.answer(
            "👥 *Приглашение в семью*\n\n"
            "Отправьте username пользователя для приглашения (например: @username)\n\n"
            "Или отправьте 'отмена' для отмены."
        )

        await callback.answer()

    except Exception as e:
        logger.error(f"Error starting invite: {e}")
        await callback.message.answer("❌ Произошла ошибка")
        await callback.answer()


@router.message(FamilyMembersStates.waiting_for_invite)
async def process_invite(message: Message, state: FSMContext, db: Database, user: dict):
    """Обработка приглашения"""
    try:
        if message.text.lower() == 'отмена':
            await message.answer("❌ Приглашение отменено")
            await state.clear()
            return

        username = message.text.strip().replace('@', '')

        if not username:
            await message.answer("❌ Пожалуйста, введите username")
            return

        family = await db.get_user_family(user.id)

        # Создаем приглашение
        invite = await db.create_family_invite(
            family_id=family.id,
            invited_by=user.id,
            invite_code=username[:20]  # Используем username как код
        )

        await message.answer(
            f"✅ *Приглашение отправлено!*\n\n"
            f"Пользователь: @{username}\n"
            f"Код приглашения: `{invite.invite_code}`\n\n"
            f"Сообщите пользователю код приглашения, "
            f"чтобы он мог присоединиться к семье."
        )

        await state.clear()

    except Exception as e:
        logger.error(f"Error processing invite: {e}")
        await message.answer("❌ Произошла ошибка при создании приглашения")
        await state.clear()


@router.callback_query(F.data.startswith("member_"))
async def manage_member(callback: CallbackQuery, state: FSMContext, db: Database, user: dict):
    """Управление конкретным участником"""
    try:
        member_id = int(callback.data.split("_")[1])

        # Получаем информацию об участнике
        member = await db.get_family_member_by_id(member_id)

        if not member:
            await callback.message.answer("❌ Участник не найден")
            await callback.answer()
            return

        family = await db.get_user_family(user.id)
        current_member = await db.get_family_member(user.id, family.id)

        # Проверяем права
        if current_member.role not in ['owner', 'admin']:
            await callback.message.answer("❌ Недостаточно прав")
            await callback.answer()
            return

        # Не позволяем управлять собой
        if member.user_id == user.id:
            await callback.message.answer("❌ Вы не можете управлять собой")
            await callback.answer()
            return

        await state.update_data(
            managing_member_id=member.user_id,
            managing_family_id=family.id
        )
        await state.set_state(FamilyMembersStates.managing_member)

        # Создаем клавиатуру управления
        builder = InlineKeyboardBuilder()

        if current_member.role == 'owner':  # Только владелец может менять роли
            builder.add(InlineKeyboardButton(
                text="🎭 Изменить роль",
                callback_data="change_role"
            ))

        builder.add(InlineKeyboardButton(
            text="🚫 Исключить",
            callback_data="remove_member"
        ))

        builder.add(InlineKeyboardButton(
            text="🔙 Назад",
            callback_data="members_back"
        ))

        builder.adjust(1)

        role_text = {
            'owner': 'Владелец',
            'admin': 'Администратор',
            'member': 'Участник'
        }.get(member.role, 'Участник')

        await callback.message.answer(
            f"👤 *Управление участником:*\n\n"
            f"*Имя:* {member.user.first_name}\n"
            f"*Username:* @{member.user.username or 'нет'}\n"
            f"*Роль:* {role_text}\n"
            f"*Вступил:* {member.joined_at.strftime('%d.%m.%Y')}\n\n"
            f"Выберите действие:",
            reply_markup=builder.as_markup()
        )

        await callback.answer()

    except Exception as e:
        logger.error(f"Error managing member: {e}")
        await callback.message.answer("❌ Произошла ошибка")
        await callback.answer()


@router.callback_query(FamilyMembersStates.managing_member, F.data == "change_role")
async def change_member_role(callback: CallbackQuery, state: FSMContext):
    """Изменить роль участника"""
    try:
        builder = InlineKeyboardBuilder()

        roles = [
            ("👑 Владелец", "owner"),
            ("⚡ Администратор", "admin"),
            ("👤 Участник", "member")
        ]

        for text, role in roles:
            builder.add(InlineKeyboardButton(
                text=text,
                callback_data=f"set_role_{role}"
            ))

        builder.add(InlineKeyboardButton(
            text="🔙 Назад",
            callback_data="manage_back"
        ))

        builder.adjust(1)

        await state.set_state(FamilyMembersStates.changing_role)

        await callback.message.answer(
            "🎭 *Выберите новую роль для участника:*",
            reply_markup=builder.as_markup()
        )

        await callback.answer()

    except Exception as e:
        logger.error(f"Error changing role: {e}")
        await callback.message.answer("❌ Произошла ошибка")
        await callback.answer()


@router.callback_query(FamilyMembersStates.changing_role, F.data.startswith("set_role_"))
async def set_new_role(callback: CallbackQuery, state: FSMContext, db: Database):
    """Установить новую роль"""
    try:
        data = await state.get_data()
        member_id = data.get('managing_member_id')
        family_id = data.get('managing_family_id')
        new_role = callback.data.split("_")[2]

        # Обновляем роль
        await db.update_family_member_role(
            user_id=member_id,
            family_id=family_id,
            new_role=new_role
        )

        role_text = {
            'owner': 'Владелец',
            'admin': 'Администратор',
            'member': 'Участник'
        }.get(new_role, 'Участник')

        await callback.message.answer(f"✅ Роль изменена на: {role_text}")

        await state.clear()
        await callback.answer()

    except Exception as e:
        logger.error(f"Error setting role: {e}")
        await callback.message.answer("❌ Произошла ошибка при изменении роли")
        await state.clear()
        await callback.answer()


@router.callback_query(FamilyMembersStates.managing_member, F.data == "remove_member")
async def remove_family_member(callback: CallbackQuery, state: FSMContext, db: Database):
    """Исключить участника из семьи"""
    try:
        data = await state.get_data()
        member_id = data.get('managing_member_id')
        family_id = data.get('managing_family_id')

        # Исключаем участника
        await db.remove_family_member(member_id, family_id)

        await callback.message.answer("✅ Участник исключен из семьи")

        await state.clear()
        await callback.answer()

    except Exception as e:
        logger.error(f"Error removing member: {e}")
        await callback.message.answer("❌ Произошла ошибка при исключении")
        await state.clear()
        await callback.answer()


@router.callback_query(F.data == "members_back")
async def back_to_members(callback: CallbackQuery, state: FSMContext):
    """Вернуться к списку участников"""
    await state.clear()
    await callback.answer("Возвращаемся...")