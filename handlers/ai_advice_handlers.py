# handlers/ai_advice_handlers.py
import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from bot.core.middlewares import get_db_session
from services.ai_advisor import AIFinancialAdvisor
from services.finance_analyzer import FinanceAnalyzer

logger = logging.getLogger(__name__)
router = Router()


class AIStates(StatesGroup):
    """Состояния для AI помощника"""
    waiting_for_category = State()
    waiting_for_savings_goal = State()
    waiting_for_question = State()


# ===== КОМАНДЫ =====

@router.message(Command("ai"))
async def cmd_ai(message: Message):
    """Команда для открытия AI помощника"""
    await show_ai_menu(message)


@router.message(F.text == "🤖 AI Советы")
async def button_ai(message: Message):
    """Кнопка AI советов"""
    await show_ai_menu(message)


async def show_ai_menu(message: Message):
    """Показывает меню AI помощника"""
    ai_service = AIFinancialAdvisor()

    if not ai_service.enabled:
        await message.answer(
            "🤖 *AI Финансовый помощник*\n\n"
            "❌ *Сейчас отключен*\n\n"
            "Для включения функций AI:\n"
            "1. Получите API ключ на platform.deepseek.com\n"
            "2. Добавьте в .env файл:\n"
            "<code>DEEPSEEK_API_KEY=ваш_ключ_тут</code>\n\n"
            "Или используйте /advice для базовых советов."
        )
        return

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📊 Полный анализ", callback_data="ai_full_analysis"),
            InlineKeyboardButton(text="🛒 По категории", callback_data="ai_category_advice")
        ],
        [
            InlineKeyboardButton(text="💰 План накоплений", callback_data="ai_savings_plan"),
            InlineKeyboardButton(text="💡 Быстрый совет", callback_data="ai_quick_tips")
        ],
        [
            InlineKeyboardButton(text="❓ Задать вопрос", callback_data="ai_ask_question"),
            InlineKeyboardButton(text="ℹ️ О помощнике", callback_data="ai_about")
        ],
        [
            InlineKeyboardButton(text="◀️ В меню", callback_data="main_menu")
        ]
    ])

    await message.answer(
        "🤖 *AI Финансовый помощник*\n\n"
        "*Статус:* ✅ Готов помочь\n\n"
        "*Что умеет:*\n"
        "• 💡 Давать персонализированные финансовые советы\n"
        "• 📊 Анализировать ваши расходы\n"
        "• 🎯 Помогать с постановкой целей\n"
        "• 💰 Оптимизировать бюджет\n"
        "• 📈 Давать инвестиционные рекомендации\n\n"
        "Выберите действие ниже 👇",
        reply_markup=keyboard
    )


# ===== ПОЛНЫЙ АНАЛИЗ =====

@router.callback_query(F.data == "ai_full_analysis")
async def ai_full_analysis(callback: CallbackQuery):
    """Полный анализ финансов с AI"""
    await callback.answer("🧠 Начинаю анализ...")

    db_session = await get_db_session(callback)
    if not db_session:
        await callback.message.answer("❌ Ошибка доступа к данным")
        return

    try:
        # Проверяем есть ли данные для анализа
        analyzer = FinanceAnalyzer(db_session, callback.from_user.id)

        # Показываем сообщение о начале анализа
        msg = await callback.message.answer("⏳ *AI анализирует ваши финансы...*\nЭто займет 10-15 секунд 🧮")

        # Получаем AI анализ
        advisor = AIFinancialAdvisor()
        advice = await advisor.analyze_finances(analyzer)

        # Удаляем сообщение о загрузке
        await msg.delete()

        # Отправляем результат
        if len(advice) > 4000:
            parts = [advice[i:i + 4000] for i in range(0, len(advice), 4000)]
            for i, part in enumerate(parts):
                if i == 0:
                    await callback.message.answer(f"📊 *Ваш финансовый анализ:*\n\n{part}")
                else:
                    await callback.message.answer(part)
        else:
            await callback.message.answer(f"📊 *Ваш финансовый анализ:*\n\n{advice}")

        # Предлагаем дополнительные действия
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="💰 План накоплений", callback_data="ai_savings_plan"),
                InlineKeyboardButton(text="🛒 Анализ категории", callback_data="ai_category_advice")
            ],
            [
                InlineKeyboardButton(text="🤖 Еще совет", callback_data="ai_full_analysis"),
                InlineKeyboardButton(text="◀️ В меню AI", callback_data="ai_menu")
            ]
        ])

        await callback.message.answer("🎯 *Что дальше?*", reply_markup=keyboard)

    except Exception as e:
        logger.error(f"Ошибка AI анализа: {e}")
        await callback.message.answer(
            "❌ *Не удалось проанализировать финансы*\n\n"
            "Возможные причины:\n"
            "• Нет добавленных транзакций\n"
            "• Проблема с API ключом\n"
            "• Ошибка соединения\n\n"
            "Попробуйте:\n"
            "1. Добавить несколько транзакций\n"
            "2. Проверить настройки API\n"
            "3. Попробовать позже"
        )


# ===== АНАЛИЗ ПО КАТЕГОРИИ =====

@router.callback_query(F.data == "ai_category_advice")
async def ai_category_advice_start(callback: CallbackQuery, state: FSMContext):
    """Начало анализа категории"""
    db_session = await get_db_session(callback)
    if not db_session:
        await callback.message.answer("❌ Ошибка доступа к данным")
        return

    try:
        # Получаем категории пользователя
        analyzer = FinanceAnalyzer(db_session, callback.from_user.id)
        category_breakdown = await analyzer.get_category_breakdown()

        if not category_breakdown:
            await callback.message.answer(
                "📁 *У вас пока нет категоризированных расходов*\n\n"
                "Добавьте несколько расходов с категориями, "
                "чтобы получить персонализированные советы по оптимизации."
            )
            return

        # Создаем клавиатуру с категориями
        buttons = []
        categories_list = list(category_breakdown.keys())

        # Группируем по 2 в ряд
        for i in range(0, len(categories_list), 2):
            row = []
            if i < len(categories_list):
                cat = categories_list[i]
                amount = category_breakdown[cat]
                row.append(InlineKeyboardButton(
                    text=f"{cat.title()} ({amount:,.0f}₽)",
                    callback_data=f"ai_cat_{cat}"
                ))
            if i + 1 < len(categories_list):
                cat = categories_list[i + 1]
                amount = category_breakdown[cat]
                row.append(InlineKeyboardButton(
                    text=f"{cat.title()} ({amount:,.0f}₽)",
                    callback_data=f"ai_cat_{cat}"
                ))
            buttons.append(row)

        # Кнопки управления
        buttons.append([
            InlineKeyboardButton(text="📊 Полный анализ", callback_data="ai_full_analysis"),
            InlineKeyboardButton(text="◀️ Назад", callback_data="ai_menu")
        ])

        keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)

        await callback.message.answer(
            "📁 *Выберите категорию для анализа:*\n\n"
            "Я дам конкретные советы по оптимизации расходов в выбранной категории.",
            reply_markup=keyboard
        )

        await state.set_state(AIStates.waiting_for_category)

    except Exception as e:
        logger.error(f"Ошибка при получении категорий: {e}")
        await callback.message.answer("❌ Не удалось получить категории. Попробуйте позже.")


@router.callback_query(F.data.startswith("ai_cat_"))
async def ai_category_analysis(callback: CallbackQuery, state: FSMContext):
    """Анализ выбранной категории"""
    category = callback.data.replace("ai_cat_", "")

    await callback.answer(f"Анализирую категорию: {category}")

    db_session = await get_db_session(callback)
    if not db_session:
        await callback.message.answer("❌ Ошибка доступа к данным")
        await state.clear()
        return

    try:
        # Сообщение о начале анализа
        msg = await callback.message.answer(f"⏳ Анализирую категорию '{category}'...")

        # Получаем данные категории
        analyzer = FinanceAnalyzer(db_session, callback.from_user.id)
        category_breakdown = await analyzer.get_category_breakdown()

        if category not in category_breakdown:
            await msg.delete()
            await callback.message.answer(f"❌ Категория '{category}' не найдена.")
            await state.clear()
            return

        # Подготавливаем данные для AI
        total_expenses = sum(category_breakdown.values())
        category_data = {
            'total': category_breakdown[category],
            'percentage': (category_breakdown[category] / total_expenses * 100) if total_expenses > 0 else 0
        }

        # Получаем AI совет
        advisor = AIFinancialAdvisor()
        advice = await advisor.get_category_advice(category, category_data)

        # Удаляем сообщение о загрузке
        await msg.delete()

        # Отправляем результат
        await callback.message.answer(
            f"🛒 *Советы по категории '{category.title()}':*\n\n{advice}"
        )

        # Кнопки для продолжения
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="📊 Полный анализ", callback_data="ai_full_analysis"),
                InlineKeyboardButton(text="🛒 Другая категория", callback_data="ai_category_advice")
            ],
            [
                InlineKeyboardButton(text="🤖 Еще совет", callback_data="ai_quick_tips"),
                InlineKeyboardButton(text="◀️ В меню AI", callback_data="ai_menu")
            ]
        ])

        await callback.message.answer("🎯 *Другие возможности:*", reply_markup=keyboard)

    except Exception as e:
        logger.error(f"Ошибка анализа категории: {e}")
        await callback.message.answer(f"❌ Не удалось проанализировать категорию '{category}'.")

    await state.clear()


# ===== ПЛАН НАКОПЛЕНИЙ =====

@router.callback_query(F.data == "ai_savings_plan")
async def ai_savings_plan_start(callback: CallbackQuery, state: FSMContext):
    """Начало создания плана накоплений"""
    await callback.message.answer(
        "💰 *Планировщик накоплений*\n\n"
        "Введите цель в формате:\n"
        "<code>СУММА МЕСЯЦЫ</code>\n\n"
        "*Примеры:*\n"
        "• <code>50000 3</code> - накопить 50,000₽ за 3 месяца\n"
        "• <code>100000 6</code> - накопить 100,000₽ за полгода\n"
        "• <code>300000 12</code> - накопить 300,000₽ за год\n\n"
        "Максимальный срок: 60 месяцев (5 лет)"
    )

    await state.set_state(AIStates.waiting_for_savings_goal)


@router.message(AIStates.waiting_for_savings_goal, F.text.regexp(r'^\d+\s+\d+$'))
async def create_savings_plan(message: Message, state: FSMContext):
    """Создание плана накоплений"""
    try:
        amount, months = map(int, message.text.split())

        # Валидация
        if amount <= 0:
            await message.answer("❌ Сумма должна быть больше 0!")
            return
        if months <= 0:
            await message.answer("❌ Количество месяцев должно быть больше 0!")
            return
        if months > 60:
            await message.answer("❌ Максимальный срок — 60 месяцев (5 лет)")
            return
        if amount > 10000000:
            await message.answer("❌ Сумма слишком большая! Максимум 10,000,000₽")
            return

        await message.answer(f"⏳ Создаю план на {amount:,}₽ за {months} месяцев...")

        # Получаем данные пользователя
        db_session = await get_db_session(message)
        if db_session:
            analyzer = FinanceAnalyzer(db_session, message.from_user.id)
            analysis = await analyzer.get_monthly_summary(months_back=3)

            monthly_income = analysis['avg_monthly_income']
            monthly_expense = analysis['avg_monthly_expense']
        else:
            # Значения по умолчанию если нет данных
            monthly_income = 50000
            monthly_expense = 40000

        # Получаем AI план
        advisor = AIFinancialAdvisor()
        plan = await advisor.create_savings_plan(amount, months, monthly_income, monthly_expense)

        # Отправляем план
        await message.answer(f"🎯 *Ваш план накоплений:*\n\n{plan}")

        # Кнопки для продолжения
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="📊 Финансовый анализ", callback_data="ai_full_analysis"),
                InlineKeyboardButton(text="💰 Новый план", callback_data="ai_savings_plan")
            ],
            [
                InlineKeyboardButton(text="🤖 Другой совет", callback_data="ai_quick_tips"),
                InlineKeyboardButton(text="◀️ В меню AI", callback_data="ai_menu")
            ]
        ])

        await message.answer("🎯 *Что дальше?*", reply_markup=keyboard)

    except ValueError:
        await message.answer("❌ Неверный формат! Используйте: <code>СУММА МЕСЯЦЫ</code>")
    except Exception as e:
        logger.error(f"Ошибка создания плана: {e}")
        await message.answer("❌ Не удалось создать план. Попробуйте позже.")

    await state.clear()


# ===== БЫСТРЫЕ СОВЕТЫ =====

@router.callback_query(F.data == "ai_quick_tips")
async def ai_quick_tips(callback: CallbackQuery):
    """Быстрые финансовые советы"""
    import random

    quick_tips = [
        "💰 *Совет дня:* Откладывайте 10% от каждой получки сразу на накопительный счет с капитализацией",
        "🛒 *Правило 24 часов:* Перед крупной покупкой ждите сутки — часто желание проходит",
        "📱 *Цифровая гигиена:* Отпишитесь от рассылок магазинов — меньше соблазнов, больше денег",
        "🍽️ *Еда:* Готовьте обед дома — экономия до 15,000₽ в месяц на доставке",
        "🚕 *Транспорт:* Ходите пешком на короткие расстояния — здоровье + экономия на транспорте",
        "💳 *Платежи:* Используйте кэшбэк-карты — возвращайте до 10% с каждой покупки",
        "📊 *Учет:* Ведите бюджет хотя бы 3 месяца — поймете куда реально уходят деньги",
        "🎯 *Цели:* Поставьте финансовую цель — мотивация экономить возрастет в разы",
        "🧾 *Чеки:* Сохраняйте чеки — помогает анализировать траты и возвращать брак",
        "🔄 *Подписки:* Регулярно анализируйте подписки — отключайте неиспользуемые сервисы",
        "🏦 *Накопления:* Автоматизируйте перевод на накопительный счет — «не вижу, не трачу»",
        "🍎 *Продукты:* Покупайте сезонные овощи и фрукты — дешевле и полезнее",
        "🚰 *Коммуналка:* Установите счетчики воды — экономия до 30% на ЖКХ",
        "📱 *Связь:* Пересмотрите тариф мобильной связи — часто есть более выгодные варианты",
        "💊 *Здоровье:* Профилактика дешевле лечения — регулярные чек-апы экономят деньги",
        "👕 *Одежда:* Покупайте качественные вещи на распродажах — служат дольше",
        "🎁 *Подарки:* Готовьте подарки своими руками — душевнее и дешевле",
        "✈️ *Путешествия:* Покупайте билеты за 2-3 месяца — экономия до 50%",
        "📚 *Образование:* Используйте бесплатные курсы и библиотеки — знания бесплатно",
        "💡 *Энергия:* Замените лампы на LED — экономия на электричестве до 80%"
    ]

    tip = random.choice(quick_tips)

    await callback.answer("🎲 Случайный совет!")
    await callback.message.answer(tip)

    # Предлагаем еще
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="💡 Еще совет", callback_data="ai_quick_tips"),
            InlineKeyboardButton(text="📊 Полный анализ", callback_data="ai_full_analysis")
        ],
        [
            InlineKeyboardButton(text="◀️ В меню AI", callback_data="ai_menu")
        ]
    ])

    await callback.message.answer("🎯 *Хотите еще советов?*", reply_markup=keyboard)


# ===== ВОПРОСЫ AI =====

@router.callback_query(F.data == "ai_ask_question")
async def ai_ask_question_start(callback: CallbackQuery, state: FSMContext):
    """Начало вопроса AI"""
    await callback.message.answer(
        "❓ *Задайте вопрос финансовому помощнику*\n\n"
        "*Примеры вопросов:*\n"
        "• Как накопить на машину?\n"
        "• Куда инвестировать 50,000₽?\n"
        "• Как экономить на продуктах?\n"
        "• Как правильно взять кредит?\n"
        "• Что такое ИИС и как он работает?\n\n"
        "Я постараюсь дать развернутый и полезный ответ! 💡"
    )

    await state.set_state(AIStates.waiting_for_question)


@router.message(AIStates.waiting_for_question)
async def ai_answer_question(message: Message, state: FSMContext):
    """Ответ на вопрос пользователя"""
    question = message.text.strip()

    if len(question) < 5:
        await message.answer("❌ Вопрос слишком короткий. Попробуйте задать более развернутый вопрос.")
        return

    await message.answer(f"🤔 *Анализирую ваш вопрос...*")

    try:
        # Получаем контекст пользователя если есть
        user_context = {}
        db_session = await get_db_session(message)
        if db_session:
            analyzer = FinanceAnalyzer(db_session, message.from_user.id)
            analysis = await analyzer.get_monthly_summary(months_back=1)
            user_context = {
                'balance': analysis['current_balance'],
                'income': analysis['avg_monthly_income'],
                'expense': analysis['avg_monthly_expense']
            }

        # Получаем ответ от AI
        advisor = AIFinancialAdvisor()
        answer = await advisor.answer_financial_question(question, user_context)

        # Отправляем ответ
        await message.answer(f"💡 *Ответ на ваш вопрос:*\n\n{answer}")

        # Кнопки для продолжения
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="❓ Еще вопрос", callback_data="ai_ask_question"),
                InlineKeyboardButton(text="📊 Анализ финансов", callback_data="ai_full_analysis")
            ],
            [
                InlineKeyboardButton(text="◀️ В меню AI", callback_data="ai_menu")
            ]
        ])

        await message.answer("🎯 *Есть еще вопросы?*", reply_markup=keyboard)

    except Exception as e:
        logger.error(f"Ошибка ответа на вопрос: {e}")
        await message.answer(
            "❌ *Не удалось обработать вопрос*\n\n"
            "Попробуйте:\n"
            "• Сформулировать вопрос иначе\n"
            "• Задать более конкретный вопрос\n"
            "• Попробовать позже\n\n"
            "Или используйте другие функции помощника."
        )

    await state.clear()


# ===== О ПОМОЩНИКЕ =====

@router.callback_query(F.data == "ai_about")
async def ai_about(callback: CallbackQuery):
    """Информация о AI помощнике"""
    about_text = """
🤖 *AI Финансовый помощник*

*О помощнике:*
Я — ваш персональный финансовый консультант, основанный на технологии DeepSeek AI. Моя задача — помочь вам разобраться в финансах и достичь финансовых целей.

*Что я умею:*
• 📊 *Анализировать* ваши доходы и расходы
• 💡 *Давать советы* по оптимизации бюджета
• 🎯 *Помогать ставить* и достигать финансовые цели
• 💰 *Создавать планы* накоплений
• 📈 *Отвечать на вопросы* по финансам и инвестициям

*Как работает:*
1. Анализирую ваши финансовые данные из бота
2. Использую AI для генерации персонализированных советов
3. Учитываю российские реалии и цены
4. Даю практические рекомендации

*Технологии:*
• DeepSeek AI — современная языковая модель
• Безопасная обработка данных
• Постоянное обучение и улучшение

*Важно:*
Я даю рекомендации, но окончательные финансовые решения принимаете вы. Все советы носят информационный характер.

🎯 *Начните с полного анализа финансов!*
"""

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📊 Начать анализ", callback_data="ai_full_analysis"),
            InlineKeyboardButton(text="❓ Задать вопрос", callback_data="ai_ask_question")
        ],
        [
            InlineKeyboardButton(text="◀️ В меню AI", callback_data="ai_menu")
        ]
    ])

    await callback.message.answer(about_text, reply_markup=keyboard)


# ===== НАЗАД В МЕНЮ AI =====

@router.callback_query(F.data == "ai_menu")
async def ai_menu(callback: CallbackQuery, state: FSMContext):
    """Возврат в меню AI"""
    await state.clear()
    await show_ai_menu(callback.message)


# ===== КОМАНДА /ADVICE (БЕЗ AI) =====

@router.message(Command("advice"))
async def cmd_advice(message: Message):
    """Базовые советы без AI"""
    import random

    basic_tips = [
        "💡 *Совет 1:* Ведите учет всех расходов хотя бы месяц — это покажет куда уходят деньги",
        "💰 *Совет 2:* Откладывайте 10% от дохода сразу после получения — «заплати сначала себе»",
        "📱 *Совет 3:* Используйте приложения для учета финансов — это упрощает контроль",
        "🛒 *Совет 4:* Составляйте список покупок перед походом в магазин — уменьшает импульсивные покупки",
        "🏦 *Совет 5:* Создайте финансовую подушку безопасности — минимум 3-6 месячных расходов",
        "🎯 *Совет 6:* Поставьте конкретную финансовую цель — это мотивирует экономить",
        "💳 *Совет 7:* Используйте cashback-карты для повседневных покупок — возвращайте часть денег",
        "📊 *Совет 8:* Регулярно анализируйте свои подписки — отключайте неиспользуемые",
        "🍎 *Совет 9:* Покупайте продукты на неделю вперед — экономит время и деньги",
        "🚰 *Совет 10:* Установите счетчики воды и электричества — платите только за реальное потребление"
    ]

    tips = random.sample(basic_tips, 3)
    response = "📚 *Базовые финансовые советы:*\n\n" + "\n\n".join(tips)

    response += "\n\n🤖 *Для персонализированных советов используйте AI помощника:* /ai"

    await message.answer(response)