# handlers/ai_advice.py
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from config.settings import settings
from services.ai_advisor import AIFinancialAdvisor
from services.finance_analyzer import FinanceAnalyzer
from keyboards.inline import get_ai_advice_keyboard, get_categories_keyboard

router = Router()


class AIStates(StatesGroup):
    waiting_for_category = State()
    waiting_for_savings_goal = State()


@router.message(Command("ai"))
async def cmd_ai_advice(message: Message):
    """Команда для получения AI-советов"""
    if not settings.AI_ENABLED:
        await message.answer(
            "🤖 <b>AI-помощник временно недоступен</b>\n\n"
            "Для включения функций AI добавьте API ключ в настройки:\n"
            "1. Получите ключ на platform.deepseek.com\n"
            "2. Добавьте в .env файл:\n"
            "<code>DEEPSEEK_API_KEY=ваш_ключ</code>\n\n"
            "Или используйте команду /advice для базовых советов."
        )
        return

    await message.answer(
        "🧠 <b>AI Финансовый помощник</b>\n\n"
        "Я проанализирую ваши финансы и дам персонализированные советы!\n\n"
        "<b>Выберите тип анализа:</b>",
        reply_markup=get_ai_advice_keyboard()
    )


@router.message(Command("advice"))
async def cmd_advice(message: Message):
    """Базовая команда советов (без AI)"""
    from bot.core.middlewares import get_db_session

    db_session = await get_db_session(message)
    if not db_session:
        await message.answer("❌ Ошибка доступа к данным")
        return

    try:
        analyzer = FinanceAnalyzer(db_session, message.from_user.id)
        analysis = await analyzer.get_monthly_summary(months_back=3)

        # Генерируем простой совет
        advice = "📊 <b>Ваш финансовый обзор:</b>\n\n"

        if analysis['problems']:
            advice += "⚠️ <b>Внимание на эти проблемы:</b>\n"
            for problem in analysis['problems'][:3]:
                advice += f"• {problem['title']}\n"
            advice += "\n"

        advice += f"<b>Статистика за {analysis['trends']['month_count']} месяцев:</b>\n"
        advice += f"• Средний доход: {analysis['avg_monthly_income']:,.0f}₽/мес\n"
        advice += f"• Средний расход: {analysis['avg_monthly_expense']:,.0f}₽/мес\n"
        advice += f"• Норма сбережений: {analysis['savings_rate']:.1f}%\n\n"

        if analysis['top_categories']:
            advice += "<b>Основные категории расходов:</b>\n"
            for cat, amount in analysis['top_categories'][:3]:
                percent = (amount / analysis['total_expense'] * 100) if analysis['total_expense'] > 0 else 0
                advice += f"• {cat.title()}: {amount:,.0f}₽ ({percent:.1f}%)\n"

        await message.answer(advice)

    except Exception as e:
        await message.answer(f"❌ Ошибка анализа: {str(e)}")


@router.callback_query(F.data == "ai_full_analysis")
async def ai_full_analysis(callback: CallbackQuery):
    """Полный анализ финансов с AI"""
    from bot.core.middlewares import get_db_session

    await callback.answer("🧠 Анализирую ваши финансы...")

    db_session = await get_db_session(callback)
    if not db_session:
        await callback.message.answer("❌ Ошибка доступа к данным")
        return

    try:
        # Проверяем есть ли данные для анализа
        analyzer = FinanceAnalyzer(db_session, callback.from_user.id)
        analysis = await analyzer.get_monthly_summary(months_back=1)  # Проверяем хотя бы за 1 месяц

        if not analysis['months']:
            await callback.message.answer(
                "📝 <b>У вас пока нет данных для анализа</b>\n\n"
                "Добавьте несколько транзакций (доходы/расходы), "
                "чтобы я мог проанализировать ваши финансы."
            )
            return

        # Показываем что анализ начался
        msg = await callback.message.answer("⏳ <b>AI анализирует ваши финансы...</b>\n"
                                            "Это займет 10-15 секунд.")

        # Полный анализ
        analysis = await analyzer.get_monthly_summary(months_back=3)

        # Получаем текущий баланс
        current_balance = await analyzer.get_current_balance()
        analysis['current_balance'] = current_balance

        # Получаем AI совет
        advisor = AIFinancialAdvisor()
        advice = await advisor.analyze_finances(analyzer)

        # Удаляем сообщение о загрузке
        await msg.delete()

        # Разбиваем длинное сообщение если нужно
        if len(advice) > 4000:
            parts = [advice[i:i + 4000] for i in range(0, len(advice), 4000)]
            for i, part in enumerate(parts):
                if i == 0:
                    await callback.message.answer(f"📊 <b>Ваш финансовый анализ:</b>\n\n{part}")
                else:
                    await callback.message.answer(part)
        else:
            await callback.message.answer(f"📊 <b>Ваш финансовый анализ:</b>\n\n{advice}")

    except Exception as e:
        await callback.message.answer(
            f"❌ <b>Ошибка анализа:</b>\n\n"
            f"{str(e)}\n\n"
            f"Проверьте:\n"
            f"1. Есть ли добавленные транзакции\n"
            f"2. Корректность API ключа\n"
            f"3. Доступ к интернету"
        )


@router.callback_query(F.data == "ai_category_advice")
async def ai_category_advice_start(callback: CallbackQuery, state: FSMContext):
    """Советы по конкретной категории"""
    from bot.core.middlewares import get_db_session

    db_session = await get_db_session(callback)
    if not db_session:
        await callback.message.answer("❌ Ошибка доступа к данным")
        return

    # Получаем категории пользователя
    analyzer = FinanceAnalyzer(db_session, callback.from_user.id)
    category_breakdown = await analyzer.get_category_breakdown()

    if not category_breakdown:
        await callback.message.answer(
            "📁 <b>У вас пока нет категоризированных расходов</b>\n\n"
            "Добавьте несколько расходов с категориями, "
            "чтобы получить персонализированные советы."
        )
        return

    await callback.message.answer(
        "📁 <b>Выберите категорию для анализа:</b>\n"
        "Я дам советы как оптимизировать траты в этой категории.",
        reply_markup=get_categories_keyboard(list(category_breakdown.keys()))
    )
    await state.set_state(AIStates.waiting_for_category)


@router.callback_query(AIStates.waiting_for_category, F.data.startswith("category_"))
async def ai_category_analysis(callback: CallbackQuery, state: FSMContext):
    """Анализ выбранной категории"""
    from bot.core.middlewares import get_db_session

    category = callback.data.replace("category_", "")

    await callback.answer(f"Анализирую категорию: {category}")

    db_session = await get_db_session(callback)
    if not db_session:
        await callback.message.answer("❌ Ошибка доступа к данным")
        await state.clear()
        return

    try:
        msg = await callback.message.answer(f"⏳ Анализирую категорию '{category}'...")

        analyzer = FinanceAnalyzer(db_session, callback.from_user.id)
        category_breakdown = await analyzer.get_category_breakdown()

        if category not in category_breakdown:
            await callback.message.answer(f"❌ Категория '{category}' не найдена в ваших расходах")
            await state.clear()
            return

        # Получаем данные по категории
        category_data = {
            'total': category_breakdown[category],
            'percentage': (category_breakdown[category] /
                           sum(category_breakdown.values()) * 100) if sum(category_breakdown.values()) > 0 else 0
        }

        # Получаем AI совет
        advisor = AIFinancialAdvisor()
        advice = await advisor.get_category_specific_advice(category, category_data)

        await msg.delete()
        await callback.message.answer(
            f"🛒 <b>Советы по категории '{category}':</b>\n\n{advice}"
        )

    except Exception as e:
        await callback.message.answer(f"❌ Ошибка: {str(e)}")

    await state.clear()


@router.callback_query(F.data == "ai_savings_plan")
async def ai_savings_plan_start(callback: CallbackQuery, state: FSMContext):
    """План накоплений"""
    await callback.message.answer(
        "💰 <b>Планировщик накоплений</b>\n\n"
        "Введите цель в формате:\n"
        "<code>100000 6</code>\n\n"
        "<b>Где:</b>\n"
        "• 100000 - сумма цели в рублях\n"
        "• 6 - количество месяцев на накопление\n\n"
        "<i>Пример: 50000 3 (накопить 50,000₽ за 3 месяца)</i>"
    )
    await state.set_state(AIStates.waiting_for_savings_goal)


@router.message(AIStates.waiting_for_savings_goal, F.text.regexp(r'^\d+\s+\d+$'))
async def create_savings_plan(message: Message, state: FSMContext):
    """Создание плана накоплений"""
    from bot.core.middlewares import get_db_session

    try:
        amount, months = map(int, message.text.split())

        if amount <= 0 or months <= 0:
            await message.answer("⚠️ Введите положительные числа!")
            return

        if months > 60:  # Максимум 5 лет
            await message.answer("⚠️ Слишком долгий срок! Максимум 60 месяцев.")
            return

        db_session = await get_db_session(message)
        if not db_session:
            await message.answer("❌ Ошибка доступа к данным")
            await state.clear()
            return

        await message.answer(f"⏳ Создаю план на {amount:,}₽ за {months} месяцев...")

        # Получаем данные пользователя
        analyzer = FinanceAnalyzer(db_session, message.from_user.id)
        analysis = await analyzer.get_monthly_summary(months_back=3)

        # Получаем AI план
        advisor = AIFinancialAdvisor()
        plan = await advisor.create_savings_plan(
            amount, months,
            analysis['avg_monthly_income'],
            analysis['avg_monthly_expense']
        )

        await message.answer(f"🎯 <b>Ваш план накоплений:</b>\n\n{plan}")

    except ValueError:
        await message.answer("⚠️ Неверный формат! Пример: <code>100000 6</code>")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {str(e)}")

    await state.clear()


@router.callback_query(F.data == "ai_quick_tips")
async def ai_quick_tips(callback: CallbackQuery):
    """Быстрые советы без анализа"""
    import random

    quick_tips = [
        "💰 <b>Совет дня:</b> Откладывайте 10% от каждой получки сразу на накопительный счет",
        "🛒 <b>Правило 24 часов:</b> Перед крупной покупкой ждите сутки - часто желание проходит",
        "📱 <b>Отпишитесь от рассылок</b> магазинов - меньше соблазнов, больше денег",
        "🍽️ <b>Готовьте обед дома</b> - экономия до 15,000₽ в месяц на доставке",
        "🚕 <b>Ходите пешком</b> на короткие расстояния - здоровье + экономия на транспорте",
        "💳 <b>Используйте кэшбэк-карты</b> - возвращайте до 10% с каждой покупки",
        "📊 <b>Ведите бюджет</b> хотя бы 3 месяца - поймете куда реально уходят деньги",
        "🎯 <b>Поставьте финансовую цель</b> - мотивация экономить возрастет в разы",
        "🧾 <b>Сохраняйте чеки</b> - помогает анализировать и возвращать брак",
        "🔄 <b>Регулярно анализируйте подписки</b> - отключайте неиспользуемые сервисы"
    ]

    tip = random.choice(quick_tips)

    await callback.answer("🎲 Случайный совет!")
    await callback.message.answer(tip)


@router.callback_query(F.data == "ai_back")
async def ai_back(callback: CallbackQuery, state: FSMContext):
    """Возврат в главное меню AI"""
    await state.clear()
    await cmd_ai_advice(callback.message)