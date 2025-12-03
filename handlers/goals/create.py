"""
Создание и редактирование финансовых целей
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from database.db import Database
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)
router = Router()

# FSM для создания целей
class GoalCreationStates(StatesGroup):
    waiting_for_name = State()
    waiting_for_amount = State()
    waiting_for_deadline = State()
    waiting_for_priority = State()
    editing_goal = State()


@router.message(Command("new_goal"))
@router.message(F.text == "🎯 Новая цель")
async def cmd_new_goal(message: Message, state: FSMContext):
    """Начать создание новой цели"""
    await state.set_state(GoalCreationStates.waiting_for_name)

    await message.answer(
        "🎯 *Создание финансовой цели*\n\n"
        "📝 *Шаг 1: Название цели*\n\n"
        "Придумайте краткое и понятное название:\n\n"
        "Примеры:\n"
        "• Новая машина\n"
        "• Отпуск в Турции\n"
        "• Ноутбук для работы\n"
        "• Подушка безопасности\n\n"
        "Введите название цели:"
    )


@router.message(GoalCreationStates.waiting_for_name)
async def process_goal_name(message: Message, state: FSMContext):
    """Обработка названия цели"""
    name = message.text.strip()

    if len(name) < 3:
        await message.answer("❌ Название должно быть не менее 3 символов")
        return

    if len(name) > 100:
        await message.answer("❌ Название слишком длинное (макс. 100 символов)")
        return

    await state.update_data(goal_name=name)
    await state.set_state(GoalCreationStates.waiting_for_amount)

    await message.answer(
        "💰 *Шаг 2: Сумма цели*\n\n"
        "Введите общую сумму, которую нужно накопить:\n\n"
        "Примеры:\n"
        "• 500000 (для автомобиля)\n"
        "• 100000 (для отпуска)\n"
        "• 50000 (для ноутбука)\n"
        "• 1000000 (для квартиры)\n\n"
        "Введите сумму в рублях:"
    )


@router.message(GoalCreationStates.waiting_for_amount)
async def process_goal_amount(message: Message, state: FSMContext):
    """Обработка суммы цели"""
    try:
        amount = float(message.text.strip().replace(',', '.'))

        if amount <= 0:
            await message.answer("❌ Сумма должна быть больше 0")
            return

        if amount > 1000000000:  # 1 миллиард
            await message.answer("❌ Сумма слишком большая")
            return

        await state.update_data(goal_amount=amount)
        await state.set_state(GoalCreationStates.waiting_for_deadline)

        # Предлагаем варианты сроков
        builder = InlineKeyboardBuilder()

        deadlines = [
            ("⏰ 1 месяц", "1"),
            ("📅 3 месяца", "3"),
            ("🗓️ 6 месяцев", "6"),
            ("📆 1 год", "12"),
            ("🎯 2 года", "24"),
            ("✏️ Ввести вручную", "custom")
        ]

        for text, months in deadlines:
            builder.add(InlineKeyboardButton(
                text=text,
                callback_data=f"deadline_{months}"
            ))

        builder.adjust(2)

        await message.answer(
            "📅 *Шаг 3: Срок цели*\n\n"
            "Выберите срок для достижения цели:",
            reply_markup=builder.as_markup()
        )

    except ValueError:
        await message.answer("❌ Пожалуйста, введите число")
    except Exception as e:
        logger.error(f"Error processing goal amount: {e}")
        await message.answer("❌ Произошла ошибка")


@router.callback_query(GoalCreationStates.waiting_for_deadline, F.data.startswith("deadline_"))
async def process_goal_deadline(callback: CallbackQuery, state: FSMContext):
    """Обработка срока цели"""
    try:
        months = callback.data.split("_")[1]

        if months == "custom":
            await callback.message.answer(
                "📝 *Введите срок в месяцах* (например: 18 для 1.5 лет):"
            )
            await callback.answer()
            return

        months_int = int(months)
        deadline_date = datetime.now() + timedelta(days=months_int * 30)

        await state.update_data(
            deadline_months=months_int,
            deadline_date=deadline_date
        )
        await state.set_state(GoalCreationStates.waiting_for_priority)

        # Предлагаем приоритеты
        builder = InlineKeyboardBuilder()

        priorities = [
            ("🔴 Высокий", "high"),
            ("🟡 Средний", "medium"),
            ("🟢 Низкий", "low")
        ]

        for text, priority in priorities:
            builder.add(InlineKeyboardButton(
                text=text,
                callback_data=f"priority_{priority}"
            ))

        builder.adjust(1)

        await callback.message.answer(
            "🎯 *Шаг 4: Приоритет цели*\n\n"
            "Выберите приоритет цели:\n\n"
            "🔴 *Высокий* — самая важная цель, откладываем в первую очередь\n"
            "🟡 *Средний* — важная, но не срочная цель\n"
            "🟢 *Низкий* — цель на будущее, можно откладывать постепенно",
            reply_markup=builder.as_markup()
        )

        await callback.answer()

    except Exception as e:
        logger.error(f"Error processing deadline: {e}")
        await callback.message.answer("❌ Произошла ошибка")
        await callback.answer()


@router.message(GoalCreationStates.waiting_for_deadline)
async def process_custom_deadline(message: Message, state: FSMContext):
    """Обработка ручного ввода срока"""
    try:
        months = float(message.text.strip().replace(',', '.'))

        if months < 1:
            await message.answer("❌ Минимальный срок — 1 месяц")
            return

        if months > 120:  # 10 лет
            await message.answer("❌ Срок слишком большой (макс. 10 лет)")
            return

        deadline_date = datetime.now() + timedelta(days=int(months * 30))

        await state.update_data(
            deadline_months=int(months),
            deadline_date=deadline_date
        )
        await state.set_state(GoalCreationStates.waiting_for_priority)

        builder = InlineKeyboardBuilder()

        priorities = [
            ("🔴 Высокий", "high"),
            ("🟡 Средний", "medium"),
            ("🟢 Низкий", "low")
        ]

        for text, priority in priorities:
            builder.add(InlineKeyboardButton(
                text=text,
                callback_data=f"priority_{priority}"
            ))

        builder.adjust(1)

        await message.answer(
            "🎯 *Шаг 4: Приоритет цели*\n\n"
            "Выберите приоритет цели:",
            reply_markup=builder.as_markup()
        )

    except ValueError:
        await message.answer("❌ Пожалуйста, введите число")
    except Exception as e:
        logger.error(f"Error processing custom deadline: {e}")
        await message.answer("❌ Произошла ошибка")


@router.callback_query(GoalCreationStates.waiting_for_priority, F.data.startswith("priority_"))
async def process_goal_priority(callback: CallbackQuery, state: FSMContext, db: Database, user: dict):
    """Обработка приоритета и сохранение цели"""
    try:
        priority = callback.data.split("_")[1]

        data = await state.get_data()

        # Проверяем обязательные поля
        required_fields = ['goal_name', 'goal_amount', 'deadline_date']
        for field in required_fields:
            if field not in data:
                await callback.message.answer("❌ Ошибка: не все данные заполнены")
                await state.clear()
                await callback.answer()
                return

        # Создаем цель
        goal = await db.create_goal(
            user_id=user.id,
            name=data['goal_name'],
            target_amount=data['goal_amount'],
            deadline=data['deadline_date'],
            priority=priority,
            current_amount=0
        )

        # Рассчитываем ежемесячный платеж
        months = data.get('deadline_months', 12)
        monthly_payment = data['goal_amount'] / months

        priority_text = {
            'high': 'Высокий',
            'medium': 'Средний',
            'low': 'Низкий'
        }.get(priority, 'Средний')

        await callback.message.answer(
            f"✅ *Цель создана успешно!*\n\n"
            f"🎯 *Название:* {data['goal_name']}\n"
            f"💰 *Целевая сумма:* {data['goal_amount']:,.2f} руб.\n"
            f"📅 *Срок:* {data['deadline_date'].strftime('%d.%m.%Y')}\n"
            f"⏰ *Осталось месяцев:* {months}\n"
            f"📊 *Приоритет:* {priority_text}\n\n"
            f"💡 *Рекомендации:*\n"
            f"• Ежемесячный платеж: {monthly_payment:,.2f} руб.\n"
            f"• Текущий прогресс: 0 руб. (0%)\n"
            f"• Добавляйте взносы через раздел 'Цели'"
        )

        await state.clear()
        await callback.answer()

    except Exception as e:
        logger.error(f"Error creating goal: {e}")
        await callback.message.answer("❌ Произошла ошибка при создании цели")
        await state.clear()
        await callback.answer()


@router.message(Command("my_goals"))
@router.message(F.text == "📋 Мои цели")
async def cmd_my_goals(message: Message, db: Database, user: dict):
    """Показать цели пользователя"""
    try:
        goals = await db.get_user_goals(user.id)

        if not goals:
            await message.answer(
                "🎯 *У вас пока нет финансовых целей*\n\n"
                "Создайте первую цель командой /new_goal"
            )
            return

        # Разделяем цели по статусу
        active_goals = [g for g in goals if not g.completed]
        completed_goals = [g for g in goals if g.completed]

        response = "🎯 *Ваши финансовые цели:*\n\n"

        if active_goals:
            response += "*📊 Активные цели:*\n"
            for goal in active_goals[:5]:  # Показываем первые 5
                progress = (goal.current_amount / goal.target_amount * 100) if goal.target_amount > 0 else 0
                months_left = max(0, (goal.deadline - datetime.now()).days // 30) if goal.deadline else 0

                progress_bar = "🟢" * int(progress / 20) + "⚪" * (5 - int(progress / 20))

                response += (
                    f"\n{progress_bar} {progress:.1f}%\n"
                    f"• *{goal.name}* — {goal.current_amount:,.2f} руб. из {goal.target_amount:,.2f} руб.\n"
                )

                if goal.deadline:
                    response += f"  📅 До {goal.deadline.strftime('%d.%m.%Y')} ({months_left} мес.)\n"

        if completed_goals:
            response += "\n*✅ Достигнутые цели:*\n"
            for goal in completed_goals[:3]:
                response += f"• {goal.name} — {goal.target_amount:,.2f} руб.\n"

        response += "\n💡 *Управление:*\n/new_goal — новая цель\n/goal_add — добавить взнос"

        await message.answer(response)

    except Exception as e:
        logger.error(f"Error showing goals: {e}")
        await message.answer("❌ Произошла ошибка при загрузке целей")


@router.message(Command("goal_add"))
async def cmd_add_to_goal(message: Message, db: Database, user: dict):
    """Добавить взнос в цель"""
    try:
        goals = await db.get_user_goals(user.id, include_completed=False)

        if not goals:
            await message.answer(
                "❌ У вас нет активных целей.\n"
                "Сначала создайте цель командой /new_goal"
            )
            return

        builder = InlineKeyboardBuilder()

        for goal in goals[:10]:  # Показываем первые 10 целей
            builder.add(InlineKeyboardButton(
                text=f"{goal.name} ({goal.current_amount:,.0f}/{goal.target_amount:,.0f} руб.)",
                callback_data=f"add_to_goal_{goal.id}"
            ))

        builder.adjust(1)

        await message.answer(
            "💰 *Добавление взноса в цель*\n\n"
            "Выберите цель:",
            reply_markup=builder.as_markup()
        )

    except Exception as e:
        logger.error(f"Error adding to goal: {e}")
        await message.answer("❌ Произошла ошибка")