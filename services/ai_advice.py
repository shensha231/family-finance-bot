# handlers/ai_advice.py
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

import config
from services.ai_advisor import AIFinancialAdvisor
from services.finance_analyzer import FinanceAnalyzer
from keyboards.inline import get_ai_advice_keyboard, get_categories_keyboard

router = Router()


class AIStates(StatesGroup):
    waiting_for_category = State()


@router.message(Command("ai_advice"))
async def cmd_ai_advice(message: Message):
    """Команда для получения AI-советов"""
    if not config.AI_ENABLED:
        await message.answer(
            "🤖 AI-помощник временно недоступен.\n"
            "Добавьте API-ключ в настройки."
        )
        return

    await message.answer(
        "🧠 <b>AI Финансовый помощник</b>\n\n"
        "Я проанализирую ваши финансы и дам персонализированные советы!\n\n"
        "Выберите тип анализа:",
        reply_markup=get_ai_advice_keyboard()
    )


@router.callback_query(F.data == "ai_full_analysis")
async def ai_full_analysis(callback: CallbackQuery):
    """Полный анализ финансов"""
    await callback.answer("Анализирую ваши финансы...")

    try:
        advisor = AIFinancialAdvisor()
        advice = await advisor.analyze_finances(callback.from_user.id)

        # Разбиваем длинное сообщение если нужно
        if len(advice) > 4000:
            parts = [advice[i:i + 4000] for i in range(0, len(advice), 4000)]
            for part in parts:
                await callback.message.answer(part)
        else:
            await callback.message.answer(f"📊 <b>Ваш финансовый анализ:</b>\n\n{advice}")

    except Exception as e:
        await callback.message.answer(
            f"⚠️ Ошибка анализа: {str(e)}\n"
            "Проверьте, есть ли у вас добавленные транзакции."
        )


@router.callback_query(F.data == "ai_category_advice")
async def ai_category_advice_start(callback: CallbackQuery, state: FSMContext):
    """Советы по конкретной категории"""
    await callback.message.answer(
        "📁 <b>Выберите категорию для анализа:</b>\n"
        "Я дам советы как оптимизировать траты в этой категории.",
        reply_markup=get_categories_keyboard()
    )
    await state.set_state(AIStates.waiting_for_category)


@router.callback_query(AIStates.waiting_for_category)
async def ai_category_analysis(callback: CallbackQuery, state: FSMContext):
    """Анализ выбранной категории"""
    category = callback.data.replace("category_", "")

    await callback.answer(f"Анализирую категорию: {category}")

    try:
        advisor = AIFinancialAdvisor()
        advice = await advisor.get_category_specific_advice(callback.from_user.id, category)

        await callback.message.answer(
            f"🛒 <b>Советы по категории '{category}':</b>\n\n{advice}"
        )

    except Exception as e:
        await callback.message.answer(f"⚠️ Ошибка: {str(e)}")

    await state.clear()


@router.callback_query(F.data == "ai_savings_plan")
async def ai_savings_plan_start(callback: CallbackQuery):
    """План накоплений"""
    await callback.message.answer(
        "💰 <b>Планировщик накоплений</b>\n\n"
        "Введите цель в формате:\n"
        "<code>100000 6</code>\n\n"
        "Где: 100000 - сумма цели, 6 - месяцев на накопление"
    )


@router.message(F.text.regexp(r'^\d+\s+\d+$'))
async def create_savings_plan(message: Message):
    """Создание плана накоплений"""
    try:
        amount, months = map(int, message.text.split())

        if amount <= 0 or months <= 0:
            await message.answer("⚠️ Введите положительные числа!")
            return

        await message.answer(f"⏳ Создаю план на {amount:,}₽ за {months} месяцев...")

        advisor = AIFinancialAdvisor()
        plan = await advisor.create_savings_plan(message.from_user.id, amount, months)

        await message.answer(f"🎯 <b>Ваш план накоплений:</b>\n\n{plan}")

    except ValueError:
        await message.answer("⚠️ Неверный формат! Пример: <code>100000 6</code>")
    except Exception as e:
        await message.answer(f"⚠️ Ошибка: {str(e)}")


@router.callback_query(F.data == "ai_quick_tips")
async def ai_quick_tips(callback: CallbackQuery):
    """Быстрые советы без анализа"""
    quick_tips = [
        "💰 <b>Совет дня:</b> Откладывайте 10% от каждой получки сразу",
        "🛒 <b>Правило 24 часов:</b> Перед крупной покупкой ждите сутки",
        "📱 <b>Отпишитесь от рассылок</b> магазинов - меньше соблазнов",
        "🍽️ <b>Готовьте обед дома</b> - экономия до 15,000₽ в месяц",
        "🚕 <b>Ходите пешком</b> на короткие расстояния - здоровье + экономия",
        "💳 <b>Используйте кэшбэк</b> карты - возвращайте до 10%",
        "📊 <b>Ведите бюджет</b> хотя бы 3 месяца - поймете куда уходят деньги",
        "🎯 <b>Поставьте финансовую цель</b> - мотивация экономить возрастет"
    ]

    import random
    tip = random.choice(quick_tips)

    await callback.answer("Вот ваш совет!")
    await callback.message.answer(tip)