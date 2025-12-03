"""
Обработчики для отслеживания целей
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from bot.core.states import GoalStates
from database.db import Database
from utils.validators import validate_amount
from utils.formatters import format_amount, format_goal_progress
import logging

logger = logging.getLogger(__name__)
router = Router()


@router.message(Command("goals"))
@router.message(F.text == "📈 Мои цели")
async def cmd_my_goals(message: Message, db: Database, user: dict):
    """Показать цели пользователя"""
    try:
        goals = await db.get_user_goals(user.id, include_completed=False)

        if not goals:
            await message.answer(
                "🎯 *У вас еще нет целей*\n\n"
                "Создайте первую цель через меню 🎯 Цели"
            )
            return

        goals_text = f"🎯 *Ваши цели ({len(goals)}):*\n\n"

        for i, goal in enumerate(goals, 1):
            progress = (goal.current_amount / goal.target_amount * 100) if goal.target_amount > 0 else 0
            remaining = goal.target_amount - goal.current_amount

            goals_text += f"{i}. *{goal.name}*\n"
            goals_text += f"   💰 Цель: {format_amount(goal.target_amount, goal.currency)}\n"
            goals_text += f"   📊 Прогресс: {progress:.1f}% ({format_amount(goal.current_amount, goal.currency)})\n"
            goals_text += f"   📈 Осталось: {format_amount(remaining, goal.currency)}\n"

            if goal.deadline:
                from datetime import datetime
                days_left = (goal.deadline - datetime.now()).days
                if days_left > 0:
                    daily_need = remaining / days_left
                    goals_text += f"   ⏰ Дней осталось: {days_left} (~{format_amount(daily_need, goal.currency)}/день)\n"
                else:
                    goals_text += f"   ⚠️ Срок истек!\n"

            goals_text += "\n"

        await message.answer(goals_text)

    except Exception as e:
        logger.error(f"Error showing goals: {e}")
        await message.answer("❌ Произошла ошибка при загрузке целей")


@router.message(F.text == "💰 Внести средства")
async def cmd_add_to_goal(message: Message, state: FSMContext, db: Database, user: dict):
    """Внести средства на цель"""
    try:
        goals = await db.get_user_goals(user.id, include_completed=False)

        if not goals:
            await message.answer("❌ У вас нет активных целей")
            return

        # Формируем список целей
        goals_list = "🎯 *Выберите цель для внесения средств:*\n\n"

        for i, goal in enumerate(goals, 1):
            progress = (goal.current_amount / goal.target_amount * 100) if goal.target_amount > 0 else 0
            goals_list += f"{i}. {goal.name} - {progress:.1f}% ({format_amount(goal.current_amount, goal.currency)}/{format_amount(goal.target_amount, goal.currency)})\n"

        goals_list += "\nОтправьте номер цели (1, 2, 3...):"

        await message.answer(goals_list)
        await state.set_state(GoalStates.waiting_for_goal_contribution)
        await state.update_data(goals=[g.id for g in goals])

    except Exception as e:
        logger.error(f"Error starting goal contribution: {e}")
        await message.answer("❌ Произошла ошибка")


@router.message(GoalStates.waiting_for_goal_contribution)
async def process_goal_selection(message: Message, state: FSMContext):
    """Обработка выбора цели"""
    try:
        goal_number = message.text.strip()

        if not goal_number.isdigit():
            await message.answer("❌ Пожалуйста, введите номер цели (число)")
            return

        goal_index = int(goal_number) - 1
        data = await state.get_data()
        goal_ids = data.get('goals', [])

        if goal_index < 0 or goal_index >= len(goal_ids):
            await message.answer(f"❌ Пожалуйста, введите число от 1 до {len(goal_ids)}")
            return

        goal_id = goal_ids[goal_index]
        await state.update_data(selected_goal_id=goal_id)

        await message.answer(
            "💰 *Внесение средств*\n\n"
            "Введите сумму, которую хотите внести на цель:"
        )

    except Exception as e:
        logger.error(f"Error processing goal selection: {e}")
        await message.answer("❌ Произошла ошибка")
        await state.clear()


@router.message(GoalStates.waiting_for_goal_contribution)
async def process_contribution_amount(message: Message, state: FSMContext, db: Database):
    """Обработка суммы взноса"""
    try:
        amount_str = message.text.strip()

        # Валидируем сумму
        is_valid, amount, error = validate_amount(amount_str)

        if not is_valid:
            await message.answer(f"❌ {error}\nПопробуйте еще раз:")
            return

        data = await state.get_data()
        goal_id = data.get('selected_goal_id')

        if not goal_id:
            await message.answer("❌ Цель не выбрана")
            await state.clear()
            return

        # Вносим средства
        goal = await db.update_goal_progress(goal_id, amount)

        if not goal:
            await message.answer("❌ Не удалось внести средства")
            await state.clear()
            return

        # Формируем сообщение об успехе
        progress = (goal.current_amount / goal.target_amount * 100) if goal.target_amount > 0 else 0

        success_text = f"""
✅ *Средства внесены!*

🎯 *Цель:* {goal.name}
💰 *Внесено:* {format_amount(amount, goal.currency)}
📊 *Новый прогресс:* {progress:.1f}% ({format_amount(goal.current_amount, goal.currency)}/{format_amount(goal.target_amount, goal.currency)})
"""

        if goal.is_completed:
            success_text += "\n🎉 *Поздравляем! Цель достигнута!*\n"

        await message.answer(success_text)
        await state.clear()

    except Exception as e:
        logger.error(f"Error processing contribution: {e}")
        await message.answer("❌ Произошла ошибка при внесении средств")
        await state.clear()