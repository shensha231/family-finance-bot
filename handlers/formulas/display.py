from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

async def show_compound_interest_formula(query, context):
    """Формула сложных процентов с гиперссылкой"""
    keyboard = [
        [InlineKeyboardButton("🧮 Рассчитать", callback_data="calc_compound")],
        [InlineKeyboardButton("🔙 Назад к формулам", callback_data="back_formulas")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    formula_text = """
📈 **ФОРМУЛА СЛОЖНЫХ ПРОЦЕНТОВ**

`C_n = C_0 × (1 + i)^n`

**Где:**
• C_n - будущая стоимость
• C_0 - начальный капитал  
• i - процентная ставка (в десятичных)
• n - количество периодов

**Пример из учебника:**
Если C_0 = 10,000€, i = 5%, n = 3 года:
C_3 = 10,000 × (1 + 0.05)³ = 11,576.25€

Эта формула показывает, как деньги растут со временем благодаря начислению процентов на проценты.

[📚 Подробнее о формуле сложных процентов](https://ru.wikipedia.org/wiki/Сложные_проценты)
    """

    await query.edit_message_text(
        formula_text,
        reply_markup=reply_markup,
        parse_mode='Markdown',
        disable_web_page_preview=True
    )

async def show_mortgage_formula(query, context):
    """Формула ипотечных платежей с гиперссылкой"""
    keyboard = [
        [InlineKeyboardButton("🏠 Рассчитать платеж", callback_data="calc_mortgage")],
        [InlineKeyboardButton("🔙 Назад к формулам", callback_data="back_formulas")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    formula_text = """
🏠 **ФОРМУЛА ИПОТЕЧНЫХ ПЛАТЕЖЕЙ**

`a = C_0 × [i × (1+i)^n] / [(1+i)^n - 1]`

**Где:**
• a - ежемесячный платеж
• C_0 - сумма кредита
• i - месячная процентная ставка
• n - количество месяцев

**Из учебника:**
Для кредита 10,000€ под 5% на 5 лет:
a = 10,000 × [0.05×(1.05)⁵] / [(1.05)⁵-1] = 2,309.75€/год

[📚 Подробнее об ипотечных расчетах](https://ru.wikipedia.org/wiki/Аннуитет)
    """

    await query.edit_message_text(
        formula_text,
        reply_markup=reply_markup,
        parse_mode='Markdown',
        disable_web_page_preview=True
    )

async def show_inflation_formula(query, context):
    """Формулы инфляции с гиперссылкой"""
    keyboard = [
        [InlineKeyboardButton("📉 Рассчитать инфляцию", callback_data="calc_inflation")],
        [InlineKeyboardButton("🔙 Назад к формулам", callback_data="back_formulas")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    formula_text = """
💰 **ФОРМУЛЫ ИНФЛЯЦИИ И ЦЕН**

**1. Уровень инфляции:**
`Инфляция = [(Индекс_тек - Индекс_пред) / Индекс_пред] × 100%`

**2. Количественная теория денег:**
`P × T = M × V`
Где P - уровень цен, T - объем товаров, M - денежная масса, V - скорость обращения

**3. Паритет покупательной способности:**
`Новый_курс = E × (ρ₁ / ρ₂)`
Где E - старый курс, ρ₁ и ρ₂ - инфляция в странах

[📚 Подробнее об инфляции](https://ru.wikipedia.org/wiki/Инфляция)
    """

    await query.edit_message_text(
        formula_text,
        reply_markup=reply_markup,
        parse_mode='Markdown',
        disable_web_page_preview=True
    )

async def show_loans_formula(query, context):
    """Формулы кредитов и займов с гиперссылкой"""
    keyboard = [
        [InlineKeyboardButton("💳 Рассчитать кредит", callback_data="calc_loan")],
        [InlineKeyboardButton("🔙 Назад к формулам", callback_data="back_formulas")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    formula_text = """
💳 **ФОРМУЛЫ КРЕДИТОВ И ПРОЦЕНТОВ**

**1. Простые проценты:**
`C_n = C_0 × (1 + n × i)`

**2. Сложные проценты:**
`C_n = C_0 × (1 + i)^n`

**3. Эквивалентная годовая ставка:**
`ЭГС = [(1 + i/n)^n - 1] × 100%`

**4. Реальная процентная ставка:**
`Реальная_ставка = Номинальная_ставка - Уровень_инфляции`

[📚 Подробнее о кредитных расчетах](https://ru.wikipedia.org/wiki/Процентная_ставка)
    """

    await query.edit_message_text(
        formula_text,
        reply_markup=reply_markup,
        parse_mode='Markdown',
        disable_web_page_preview=True
    )

async def show_stats_formula(query, context):
    """Статистические формулы с гиперссылкой"""
    keyboard = [
        [InlineKeyboardButton("📊 Рассчитать статистику", callback_data="calc_stats")],
        [InlineKeyboardButton("🔙 Назад к формулам", callback_data="back_formulas")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    formula_text = """
📊 **СТАТИСТИЧЕСКИЕ ФОРМУЛЫ**

**1. Среднее арифметическое:**
`x̄ = (x₁ + x₂ + ... + xₙ) / n`

**2. Стандартное отклонение:**
`σ = √[Σ(xᵢ - x̄)² / N]`

**3. Корреляция:**
`r = [Σ(xᵢ - x̄)(yᵢ - ȳ)] / [√Σ(xᵢ - x̄)² × √Σ(yᵢ - ȳ)²]`

**4. Вероятность (биномиальное распределение):**
`P(k) = C(n,k) × p^k × (1-p)^(n-k)`

[📚 Подробнее о статистических формулах](https://ru.wikipedia.org/wiki/Математическая_статистика)
    """

    await query.edit_message_text(
        formula_text,
        reply_markup=reply_markup,
        parse_mode='Markdown',
        disable_web_page_preview=True
    )

async def show_roi_formula(query, context):
    """Формулы ROI и инвестиций с гиперссылкой"""
    keyboard = [
        [InlineKeyboardButton("🎯 Рассчитать ROI", callback_data="calc_roi")],
        [InlineKeyboardButton("🔙 Назад к формулам", callback_data="back_formulas")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    formula_text = """
🎯 **ФОРМУЛЫ ROI И ИНВЕСТИЦИЙ**

**1. Рентабельность инвестиций (ROI):**
`ROI = (Прибыль / Вложенный_капитал) × 100%`

**2. Чистая приведенная стоимость (NPV):**
`NPV = -C₀ + Σ[aₜ / (1 + r)^t]`

**3. Внутренняя норма доходности (IRR):**
`NPV = 0 при r = IRR`

**4. Экономическая добавленная стоимость:**
`EVA = B - i × C`
Где B - прибыль, i - процентная ставка, C - капитал

[📚 Подробнее об инвестиционных показателях](https://ru.wikipedia.org/wiki/Рентабельность_инвестиций)
    """

    await query.edit_message_text(
        formula_text,
        reply_markup=reply_markup,
        parse_mode='Markdown',
        disable_web_page_preview=True
    )