Эвелинка, [23.10.2025 0:39]
import logging
import sqlite3
import secrets
from datetime import datetime, timedelta
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Настройки
logging.basicConfig(level=logging.INFO)
TOKEN = "8286371039:AAGP1robH37dj2FV8Jy3j5_lwNQGrpgDXkY"

# Инициализация базы данных
def init_db():
    conn = sqlite3.connect('family_finance.db')
    cur = conn.cursor()
    
    cur.execute('''
        CREATE TABLE IF NOT EXISTS families (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            family_name TEXT,
            family_code TEXT UNIQUE,
            created_by INTEGER,
            created_date TEXT
        )
    ''')
    
    cur.execute('''
        CREATE TABLE IF NOT EXISTS family_members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE,
            user_name TEXT,
            family_id INTEGER,
            join_date TEXT,
            FOREIGN KEY (family_id) REFERENCES families (id)
        )
    ''')
    
    cur.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            family_id INTEGER,
            amount REAL,
            category TEXT,
            description TEXT,
            date TEXT,
            is_common BOOLEAN DEFAULT FALSE
        )
    ''')
    
    conn.commit()
    conn.close()

init_db()

# Вспомогательные функции
def get_user_family(user_id):
    conn = sqlite3.connect('family_finance.db')
    cur = conn.cursor()
    cur.execute('''
        SELECT f.id, f.family_name, f.family_code 
        FROM families f 
        JOIN family_members fm ON f.id = fm.family_id 
        WHERE fm.user_id = ?
    ''', (user_id,))
    family = cur.fetchone()
    conn.close()
    return family

# ==================== УМНЫЙ АНАЛИЗ ====================

def get_financial_analysis(family_id):
    """Получает полный финансовый анализ семьи"""
    conn = sqlite3.connect('family_finance.db')
    cur = conn.cursor()
    
    # Период для анализа (последние 30 дней)
    month_ago = (datetime.now() - timedelta(days=30)).isoformat()
    
    # Основные финансовые показатели
    cur.execute('''
        SELECT 
            SUM(CASE WHEN amount > 0 THEN amount ELSE 0 END) as total_income,
            SUM(CASE WHEN amount < 0 THEN amount ELSE 0 END) as total_expenses,
            COUNT(CASE WHEN amount > 0 THEN 1 END) as income_count,
            COUNT(CASE WHEN amount < 0 THEN 1 END) as expense_count
        FROM transactions 
        WHERE family_id = ? AND date > ?
    ''', (family_id, month_ago))
    
    result = cur.fetchone()
    income = result[0] or 0
    expenses = abs(result[1] or 0)
    income_count = result[2] or 0
    expense_count = result[3] or 0
    
    # Расходы по категориям
    cur.execute('''
        SELECT category, SUM(amount), COUNT(*)
        FROM transactions 
        WHERE family_id = ? AND amount < 0 AND date > ?
        GROUP BY category 
        ORDER BY SUM(amount)
    ''', (family_id, month_ago))
    
    expenses_by_category = []
    for category, amount, count in cur.fetchall():
        expenses_by_category.append({
            'category': category,
            'amount': abs(amount),
            'count': count
        })
    
    # Доходы по категориям
    cur.execute('''
        SELECT category, SUM(amount), COUNT(*)
        FROM transactions 
        WHERE family_id = ? AND amount > 0 AND date > ?
        GROUP BY category 
        ORDER BY SUM(amount) DESC
    ''', (family_id, month_ago))
    
    income_by_category = []
    for category, amount, count in cur.fetchall():
        income_by_category.append({
            'category': category,
            'amount': amount,
            'count': count
        })
    
    conn.close()
    
    return {
        'income': income,
        'expenses': expenses,
        'income_count': income_count,
        'expense_count': expense_count,
        'expenses_by_category': expenses_by_category,

Эвелинка, [23.10.2025 0:39]
'income_by_category': income_by_category,
        'savings': income - expenses,
        'savings_rate': ((income - expenses) / income * 100) if income > 0 else 0
    }

def get_category_specific_advice(category, amount, total_expenses):
    """Возвращает специфические советы для категории"""
    percentage = (amount / total_expenses * 100) if total_expenses > 0 else 0
    
    advice_map = {
        'продукты': [
            "Планируйте меню на неделю",
            "Покупайте оптом в гипермаркетах", 
            "Используйте скидочные карты",
            "Готовьте дома вместо кафе"
        ],
        'транспорт': [
            "Объединяйте поездки",
            "Рассмотрите общественный транспорт",
            "Следите за расходом топлива",
            "Планируйте маршруты заранее"
        ],
        'развлечения': [
            "Установите месячный лимит",
            "Ищите бесплатные мероприятия",
            "Используйте скидки студентам/пенсионерам",
            "Чередуйте платные и бесплатные развлечения"
        ],
        'коммуналка': [
            "Установите счетчики воды и электричества",
            "Используйте энергосберегающие приборы",
            "Оплачивайте без комиссии через банк",
            "Следите за тарифами"
        ],
        'одежда': [
            "Покупайте вне сезона на распродажах",
            "Составляйте базовый гардероб",
            "Отдавайте предпочтение качеству, а не количеству",
            "Используйте секонд-хенды для экспериментов"
        ]
    }
    
    if category.lower() in advice_map:
        advice_list = advice_map[category.lower()]
        if percentage > 30:
            return f"СЛИШКОМ МНОГО! {advice_list[0]}. {advice_list[1]}"
        elif percentage > 15:
            return advice_list[0] + ". " + advice_list[1]
        else:
            return advice_list[2] if len(advice_list) > 2 else advice_list[0]
    
    return "Проанализируйте возможность оптимизации"

def get_motivation_phrase(savings_rate):
    """Возвращает мотивационную фразу"""
    if savings_rate < 0:
        return "Не отчаивайтесь! Каждый финансовый успех начинается с осознания проблемы!"
    elif savings_rate < 10:
        return "Маленькие шаги ведут к большим результатам! Продолжайте работать над бюджетом!"
    elif savings_rate < 20:
        return "Отличный прогресс! Вы на правильном пути к финансовой свободе!"
    else:
        return "Великолепно! Вы мастер финансового планирования! Так держать!"

Эвелинка, [23.10.2025 0:39]
def generate_personalized_advice(data, family_name):
    """Генерирует персонализированные советы на основе данных"""
    
    income = data['income']
    expenses = data['expenses']
    savings = data['savings']
    savings_rate = data['savings_rate']
    
    advice = f"🧠 Умный анализ семьи: {family_name}**\n\n"
    
    # Анализ общей ситуации
    if income == 0:
        advice += "📝 **Статус: Данных о доходах нет\n"
        advice += "💡 Совет: Начните добавлять доходы командой `/add 50000 зарплата`\n\n"
    else:
        # Анализ сбережений
        if savings_rate < 0:
            advice += "🚨 КРИТИЧЕСКАЯ СИТУАЦИЯ**\n"
            advice += f"• Тратите на {abs(savings_rate):.1f}% больше, чем зарабатываете\n"
            advice += "• Срочно сокращайте расходы!\n\n"
        elif savings_rate < 10:
            advice += "⚠️ **ТРЕБУЕТ ВНИМАНИЯ**\n"
            advice += f"• Норма сбережений: {savings_rate:.1f}% (низкая)\n"
            advice += "• Рекомендуется: 15-20%\n\n"
        elif savings_rate < 20:
            advice += "✅ **СТАБИЛЬНО**\n"
            advice += f"• Норма сбережений: {savings_rate:.1f}%\n"
            advice += "• Хороший результат!\n\n"
        else:
            advice += "🎉 **ОТЛИЧНЫЕ РЕЗУЛЬТАТЫ**\n"
            advice += f"• Норма сбережений: {savings_rate:.1f}%\n"
            advice += "• Превосходно управляете бюджетом!\n\n"
    
    # Анализ структуры расходов
    if data['expenses_by_category']:
        advice += "📊 **Анализ расходов:**\n"
        
        total_expenses = sum(item['amount'] for item in data['expenses_by_category'])
        
        for i, expense in enumerate(data['expenses_by_category'][:3], 1):
            percentage = (expense['amount'] / total_expenses * 100) if total_expenses > 0 else 0
            emoji = "🔴" if percentage > 40 else "🟡" if percentage > 20 else "🟢"
            advice += f"{emoji} {expense['category']}: {percentage:.1f}% ({expense['amount']:.0f} руб.)\n"
        
        advice += "\n"
        
        # Специфические советы по топ-категориям
        advice += "💡 **Рекомендации по оптимизации:**\n"
        
        for expense in data['expenses_by_category'][:2]:
            category_advice = get_category_specific_advice(expense['category'], expense['amount'], total_expenses)
            if category_advice:
                advice += f"• {expense['category']}:

Эвелинка, [23.10.2025 0:39]
{category_advice}\n"
    
    # Анализ доходов
    if data['income_by_category']:
        advice += "\n💰 **Источники доходов:**\n"
        for income_item in data['income_by_category'][:3]:
            percentage = (income_item['amount'] / income * 100) if income > 0 else 0
            advice += f"• {income_item['category']}: {percentage:.1f}%\n"
    
    # Общие рекомендации
    advice += "\n🎯 **Общие рекомендации:**\n"
    
    if data['expense_count'] < 10:
        advice += "• Добавляйте больше операций для точного анализа\n"
    
    if savings_rate < 15 and income > 0:
        advice += "• Увеличьте норму сбережений до 15-20%\n"
        advice += "• Проанализируйте регулярные платежи\n"
    
    if len(data['expenses_by_category']) > 8:
        advice += "• Слишком много категорий расходов - объедините похожие\n"
    
    # Мотивационная фраза
    motivation = get_motivation_phrase(savings_rate)
    advice += f"\n💪 {motivation}"
    
    return advice

def create_main_keyboard(has_family=False):
    """Создает основную клавиатуру в зависимости от наличия семьи"""
    if has_family:
        # Клавиатура для пользователей в семье
        keyboard = [
            [KeyboardButton("➕ Добавить доход"), KeyboardButton("➖ Добавить расход")],
            [KeyboardButton("📊 Статистика"), KeyboardButton("🧠 Умный анализ")],
            [KeyboardButton("💡 Советы"), KeyboardButton("👥 Инфо о семье")],
            [KeyboardButton("📋 Все команды")]
        ]
    else:
        # Клавиатура для пользователей без семьи
        keyboard = [
            [KeyboardButton("🏠 Создать семью"), KeyboardButton("🔗 Вступить в семью")],
            [KeyboardButton("📋 Все команды"), KeyboardButton("💡 О боте")]
        ]
    
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

# ==================== УМНЫЕ СОВЕТЫ ====================

def generate_smart_advice(question, financial_context, family):
    """Генерирует умные советы на основе вопроса"""
    question_lower = question.lower()
    
    # Определяем тип вопроса и даем релевантный ответ
    if any(word in question_lower for word in ["распредел", "распред", "бюджет", "доход", "зарплат"]):
        return """📊 **Как распределить доходы:

🎯 Правило 50/30/20:
• 50% - обязательные расходы (жилье, еда, коммуналка, транспорт)
• 30% - желания (развлечения, хобби, отдых, подарки)  
• 20% - сбережения и инвестиции

💡 Советы:
1. Начните с учета всех доходов
2. Определите обязательные платежи
3. Установите лимиты на развлечения
4. Автоматизируйте переводы в сбережения

🚀 Действие: Добавьте ваш доход командой /add 50000 зарплата"""
    
    elif any(word in question_lower for word in ["эконом", "сэкономить", "сохран", "трат", "меньше"]):
        return """💰 Как экономить бюджет:

🔍 Анализ расходов:
• Отслеживайте все покупки 2-4 недели
• Найдите "невидимые" траты (кофе навынос, такси)
• Проанализируйте подписки и регулярные платежи

🎯 Стратегии экономии:
• Планируйте покупки заранее
• Используйте кэшбэк и скидки
• Готовьте дома вместо кафе
• Объединяйте поездки

💡 Совет: Используйте /smart_analysis для анализа ваших расходов!"""
    
    elif any(word in question_lower for word in ["подушк", "сбережен", "накоп", "отлож"]):
        return """🏦 Финансовая подушка безопасности:

🎯 Цель: 3-6 месячных расходов
• Рассчитайте месячные траты
• Умножьте на 3-6 месяцев
• Постепенно накапливайте

💡 Как создать:
1. Открыть отдельный счет
2. Автоматизировать переводы (10-20% дохода)
3. Не трогать эти деньги
4. Пополнять при возможности

🚀 Начните с 1000 руб.! Каждая сумма важна!"""
    
    elif any(word in question_lower for word in ["долг", "кредит", "заем", "долж"]):
        return """🚨 Работа с долгами:

📋 План действий:
1. Составьте полный список долгов
2. Расставьте приоритеты (высокие проценты первыми)
3. Рассмотрите рефинансирование
4. Создайте график погашения

💡 Стратегии:
• "Снежный ком" - маленькие долги первыми
• "Лавина" - высокие проценты первыми
• Переговоры с кредиторами

Эвелинка, [23.10.2025 0:39]
⚠️ Важно: Не берите новые кредиты для погашения старых!"""
    
    elif any(word in question_lower for word in ["инвест", "влож", "акци", "актив"]):
        return """📈 Основы инвестиций:

🎯 Для начинающих:
• ИИС (Индивидуальный инвестиционный счет)
• ETF фонды
• Облигации
• Банковские вклады

💡 Принципы:
1. Диверсификация ("не кладите все яйца в одну корзину")
2. Долгосрочная перспектива
3. Регулярные вложения
4. Обучение

🚀 Начните с 1000 руб. через мобильное приложение банка!"""
    
    else:
        return """💡 Общий финансовый совет:

📊 Основные принципы:
• Ведите учет всех доходов и расходов
• Ставьте конкретные финансовые цели
• Создайте бюджет и следуйте ему
• Регулярно анализируйте финансы

🎯 Что делать сейчас:
1. Добавьте доходы и расходы в бота
2. Проанализируйте статистику
3. Поставьте финансовую цель
4. Начните откладывать

💬 Уточните вопрос для более точного ответа!
Например: "Как распределить бюджет на 100000 рублей?" """

async def family_advice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Умные советы по бюджету"""
    user_id = update.effective_user.id
    family = get_user_family(user_id)
    
    if context.args:
        user_question = " ".join(context.args)
        
        # Показываем, что бот думает
        thinking_msg = await update.message.reply_text("🧠 Анализирую ваш вопрос...")
        
        try:
            # Получаем финансовый контекст пользователя
            financial_context = ""
            if family:
                family_id = family[0]
                financial_data = get_financial_analysis(family_id)
                financial_context = f"Финансовая ситуация пользователя:\n- Доходы за месяц: {financial_data['income']} руб.\n- Расходы за месяц: {financial_data['expenses']} руб.\n- Норма сбережений: {financial_data['savings_rate']:.1f}%\n- Основные категории расходов: {', '.join([item['category'] for item in financial_data['expenses_by_category'][:3]])}"
            
            # Генерируем умный совет
            gpt_answer = generate_smart_advice(user_question, financial_context, family)
            
            # Удаляем сообщение "Думаю..."
            await thinking_msg.delete()
            
            await update.message.reply_text(
                f"💡 Ответ на ваш вопрос:**\n\n{gpt_answer}\n\n"
                f"Есть еще вопросы? Спросите! 🤗"
            )
            
        except Exception as e:
            await thinking_msg.delete()
            # Fallback на обычные советы
            fallback_advice = generate_smart_advice(user_question, "", family)
            await update.message.reply_text(
                f"💡 **Ответ на ваш вопрос:**\n\n{fallback_advice}\n\n"
                f"Есть еще вопросы? Спросите! 🤗"
            )
    
    else:
        # Если нет аргументов - показываем инструкцию
        advice_text = """
🧠 **УМНЫЕ ФИНАНСОВЫЕ СОВЕТЫ

💬 Задайте любой вопрос о бюджете:
/advice Как распределить доходы?
/advice Как экономить на продуктах?  
/advice Что делать если трачу больше чем зарабатываю?
/advice Как создать финансовую подушку?
/advice Как планировать бюджет на месяц?

📊 Или получите общие рекомендации:

🎯 Правило 50/30/20:
• 50% - обязательные расходы (жилье, еда, коммуналка)
• 30% - желания (развлечения, хобби, отдых)  
• 20% - сбережения и инвестиции

💪 Полезные привычки:
• Ведите учет всех операций
• Планируйте бюджет на месяц
• Обсуждайте крупные покупки
• Создайте финансовую подушку

🚀 Начните прямо сейчас!
Добавьте ваши доходы и расходы для персонализированных советов!
        """
        
        await update.message.reply_text(advice_text, parse_mode='Markdown')

Эвелинка, [23.10.2025 0:39]
# Основные команды бота
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id
    
    family = get_user_family(user_id)
    has_family = family is not None
    
    reply_markup = create_main_keyboard(has_family)
    
    if has_family:
        family_id, family_name, family_code = family
        await update.message.reply_html(
            f"👋 С возвращением, {user.mention_html()}!\n"
            f"🏠 Вы в семье: {family_name}\n\n"
            "Используйте кнопки ниже или команды:\n"
            "• /add - Добавить операцию\n"
            "• /stats - Статистика\n"
            "• /advice - Умные советы\n"
            "• /family_info - Инфо о семье",
            reply_markup=reply_markup
        )
    else:
        await update.message.reply_html(
            f"Привет, {user.mention_html()}! 👋\n"
            "Я бот для ведения семейного бюджета 💰\n\n"
            "Я помогу вам:\n"
            "• 📊 Учитывать доходы и расходы\n"
            "• 👥 Вести общий семейный бюджет\n"
            "• 💡 Получать умные финансовые советы\n"
            "• 🎯 Достигать финансовых целей\n\n"
            "Выберите действие:",
            reply_markup=reply_markup
        )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает все доступные команды"""
    help_text = """
📋 ВСЕ ДОСТУПНЫЕ КОМАНДЫ:

🏠 Управление семьей:
/create_family Название - Создать семью
/join КОД - Вступить в семью
/family_info - Информация о семье

💰 Финансы:
/add СУММА КАТЕГОРИЯ - Добавить операцию
/stats - Статистика
/family_stats - Статистика семьи

🧠 Умный анализ:
/smart_analysis - Полный анализ финансов с советами
/quick_advice - Быстрая оценка ситуации  
/category_advice <категория> - Советы по конкретной категории
/ai - Короткая команда для умного анализа

💡 Умные советы:
/advice <вопрос> - Задайте любой вопрос о финансах
/advice - Показать все возможности

💡 Примеры вопросов:
/advice Как распределить бюджет?
/advice Как экономить на продуктах?  
/advice Что такое финансовая подушка?
/advice Как избавиться от долгов?
/advice С чего начать инвестировать?

🎯 Быстрый старт:
1. /create_family СемьяИвановых
2. /add 50000 зарплата
3. /add -1500 продукты
4. /smart_analysis
    """
    
    await update.message.reply_text(help_text, parse_mode='Markdown')

Эвелинка, [23.10.2025 0:39]
async def handle_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка нажатий кнопок"""
    text = update.message.text
    user_id = update.effective_user.id
    family = get_user_family(user_id)
    
    if text == "🏠 Создать семью":
        await update.message.reply_text(
            "🏠 Создание семьи**\n\n"
            "Чтобы создать семью, введите команду:\n"
            "`/create_family НазваниеСемьи`\n\n"
            "📝 **Пример:**\n"
            "`/create_family Семья Ивановых`\n"
            "`/create_family Наша семья`\n\n"
            "После создания вы получите код для приглашения других участников!",
            parse_mode='Markdown'
        )
    
    elif text == "🔗 Вступить в семью":
        await update.message.reply_text(
            "🔗 **Вступление в семью**\n\n"
            "Чтобы вступить в семью, введите команду:\n"
            "`/join КОД_СЕМЬИ`\n\n"
            "🔑 **Где взять код?**\n"
            "Попросите код у создателя семьи\n\n"
            "📝 **Пример:**\n"
            "`/join A1B2C3D4`",
            parse_mode='Markdown'
        )
    
    elif text == "➕ Добавить доход":
        if not family:
            await update.message.reply_text("Сначала создайте или присоединитесь к семье!")
            return
        await update.message.reply_text(
            "💰 **Добавление дохода**\n\n"
            "Введите команду:\n"
            "`/add СУММА КАТЕГОРИЯ [описание]`\n\n"
            "📝 **Примеры:**\n"
            "`/add 50000 зарплата`\n"
            "`/add 15000 аванс`\n"
            "`/add 5000 подработка репетиторство`",
            parse_mode='Markdown'
        )
    
    elif text == "➖ Добавить расход":
        if not family:
            await update.message.reply_text("Сначала создайте или присоединитесь к семье!")
            return
        await update.message.reply_text(
            "🛒 **Добавление расхода**\n\n"
            "Введите команду:\n"
            "`/add -СУММА КАТЕГОРИЯ [описание]`\n\n"
            "📝 **Примеры:**\n"
            "`/add -1500 продукты`\n"
            "`/add -500 транспорт такси`\n"
            "`/add -3000 развлечения кино`",
            parse_mode='Markdown'
        )
    
    elif text == "📊 Статистика":
        if not family:
            await update.message.reply_text("Сначала создайте или присоединитесь к семье!")
            return
        await family_stats(update, context)
    
    elif text == "🧠 Умный анализ":
        if not family:
            await update.message.reply_text("Сначала создайте или присоединитесь к семье!")
            return
        await smart_analysis(update, context)
    
    elif text == "💡 Советы":
        # Показываем инструкцию для умных советов
        await update.message.reply_text(
            "🧠 **Умные финансовые советы**\n\n"
            "💬 **Задайте вопрос о:**\n"
            "• Распределении доходов\n"
            "• Экономии бюджета\n" 
            "• Финансовой подушке\n"
            "• Кредитах и долгах\n"
            "• Инвестициях\n\n"
            "📝 **Просто напишите ваш вопрос ниже!**\n"
            "Или используйте команду: `/advice ваш вопрос`\n\n"
            "🎯 **Примеры:**\n"
            "Как распределить бюджет на 100000 рублей?\n"
            "Как экономить на продуктах?\n"
            "Что такое финансовая подушка?",
            parse_mode='Markdown'
        )
    
    elif text == "👥 Инфо о семье":
        if not family:
            await update.message.reply_text("Сначала создайте или присоединитесь к семье!")
            return
        await family_info(update, context)
    
    elif text == "📋 Все команды":
        await help_command(update, context)
    
    elif text == "💡 О боте":
        await update.message.reply_text(
            "🤖 **О боте**\n\n"
            "Я помогаю семьям управлять бюджетом:\n\n"
            "✅ Учет доходов и расходов\n"
            "✅ Общий семейный бюджет\n"
            "✅ Статистика и аналитика\n"
            "✅ Умные финансовые советы\n"
            "✅ Планирование целей\n\n"
            "💡 **Особенности:**\n"
            "• Умный анализ

Эвелинка, [23.10.2025 0:39]
ваших финансов\n"
            "• Персонализированные рекомендации\n"
            "• Ответы на любые вопросы о деньгах\n"
            "• Простое управление через кнопки\n\n"
            "Начните с создания семьи! 🏠",
            parse_mode='Markdown'
        )
    
    else:
        await update.message.reply_text(
            "Используйте кнопки меню или команду /help для списка всех команд"
        )

async def create_family(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Создание семьи"""
    user = update.effective_user
    user_id = user.id
    
    if get_user_family(user_id):
        await update.message.reply_text("❌ Вы уже состоите в семье!")
        return
    
    if context.args:
        family_name = " ".join(context.args)
        family_code = secrets.token_hex(4).upper()
        
        conn = sqlite3.connect('family_finance.db')
        cur = conn.cursor()
        
        cur.execute(
            "INSERT INTO families (family_name, family_code, created_by, created_date) VALUES (?, ?, ?, ?)",
            (family_name, family_code, user_id, datetime.now().isoformat())
        )
        family_id = cur.lastrowid
        
        cur.execute(
            "INSERT INTO family_members (user_id, user_name, family_id, join_date) VALUES (?, ?, ?, ?)",
            (user_id, user.full_name, family_id, datetime.now().isoformat())
        )
        
        conn.commit()
        conn.close()
        
        # Обновляем клавиатуру
        reply_markup = create_main_keyboard(True)
        
        await update.message.reply_text(
            f"🎉 **Семья создана!**\n\n"
            f"🏠 Название: {family_name}\n"
            f"🔑 Код приглашения: `{family_code}`\n\n"
            "📣 **Что дальше?**\n"
            "• Передайте код другим членам семьи\n"
            "• Начните добавлять доходы и расходы\n"
            "• Используйте кнопки для управления бюджетом",
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
    else:
        await update.message.reply_text(
            "❌ Укажите название семьи!\n\n"
            "📝 **Пример:**\n"
            "`/create_family Семья Ивановых`\n"
            "`/create_family Наша дружная семья`",
            parse_mode='Markdown'
        )

async def join_family(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Вступление в семью"""
    user = update.effective_user
    user_id = user.id
    
    if get_user_family(user_id):
        await update.message.reply_text("❌ Вы уже состоите в семье!")
        return
    
    if context.args:
        family_code = context.args[0].upper()
        
        conn = sqlite3.connect('family_finance.db')
        cur = conn.cursor()
        cur.execute("SELECT id, family_name FROM families WHERE family_code = ?", (family_code,))
        family = cur.fetchone()
        
        if family:
            family_id, family_name = family
            cur.execute(
                "INSERT INTO family_members (user_id, user_name, family_id, join_date) VALUES (?, ?, ?, ?)",
                (user_id, user.full_name, family_id, datetime.now().isoformat())
            )
            conn.commit()
            conn.close()
            
            # Обновляем клавиатуру
            reply_markup = create_main_keyboard(True)
            
            await update.message.reply_text(
                f"🎉 **Вы в семье!**\n\n"
                f"🏠 Вы присоединились к семье: {family_name}\n\n"
                "📣 **Что дальше?**\n"
                "• Добавляйте доходы и расходы\n"
                "• Смотрите общую статистику\n"
                "• Получайте финансовые советы",
                reply_markup=reply_markup
            )
        else:
            await update.message.reply_text("❌ Семья с таким кодом не найдена!")
    else:
        await update.message.reply_text(
            "❌ Укажите код семьи!\n\n"
            "📝 **Пример:**\n"
            "`/join A1B2C3D4`",
            parse_mode='Markdown'
        )

Эвелинка, [23.10.2025 0:39]
async def add_transaction(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Добавление транзакции"""
    user_id = update.effective_user.id
    family = get_user_family(user_id)
    
    if not family:
        await update.message.reply_text("❌ Сначала создайте или присоединитесь к семье!")
        return
    
    if context.args and len(context.args) >= 2:
        try:
            amount = float(context.args[0])
            category = context.args[1]
            description = " ".join(context.args[2:]) if len(context.args) > 2 else ""
            
            family_id = family[0]
            
            conn = sqlite3.connect('family_finance.db')
            cur = conn.cursor()
            cur.execute(
                """INSERT INTO transactions 
                (user_id, family_id, amount, category, description, date) 
                VALUES (?, ?, ?, ?, ?, ?)""",
                (user_id, family_id, amount, category, description, datetime.now().isoformat())
            )
            conn.commit()
            conn.close()
            
            operation_type = "💵 Доход" if amount > 0 else "🛒 Расход"
            emoji = "✅" if amount > 0 else "📝"
            await update.message.reply_text(
                f"{emoji} {operation_type} добавлен**\n\n"
                f"📁 Категория: {category}\n"
                f"💰 Сумма: {abs(amount):.2f} руб.\n"
                f"📋 Описание: {description if description else 'нет'}"
            )
            
        except ValueError:
            await update.message.reply_text(
                "❌ Ошибка формата!**\n\n"
                "📝 **Правильный формат:**\n"
                "`/add СУММА КАТЕГОРИЯ [описание]`\n\n"
                "💡 **Примеры:**\n"
                "`/add 50000 зарплата`\n"
                "`/add -1500 продукты еда на неделю`\n"
                "`/add -500 транспорт такси до работы`"
            )
    else:
        await update.message.reply_text(
            "❌ **Недостаточно параметров!**\n\n"
            "📝 **Правильный формат:**\n"
            "`/add СУММА КАТЕГОРИЯ [описание]`\n\n"
            "💡 **Примеры:**\n"
            "`/add 50000 зарплата`\n"
            "`/add -1500 продукты`\n"
            "`/add -500 транспорт такси`"
        )

# ==================== ДОПОЛНИТЕЛЬНЫЕ ФУНКЦИИ ====================

Эвелинка, [23.10.2025 0:39]
async def family_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает статистику семьи"""
    user_id = update.effective_user.id
    family = get_user_family(user_id)
    
    if not family:
        await update.message.reply_text("❌ Сначала создайте или присоединитесь к семье!")
        return
    
    family_id, family_name, family_code = family
    
    conn = sqlite3.connect('family_finance.db')
    cur = conn.cursor()
    
    # Общая статистика
    cur.execute('''
        SELECT 
            SUM(CASE WHEN amount > 0 THEN amount ELSE 0 END) as total_income,
            SUM(CASE WHEN amount < 0 THEN amount ELSE 0 END) as total_expenses,
            COUNT(*) as total_transactions
        FROM transactions 
        WHERE family_id = ?
    ''', (family_id,))
    
    result = cur.fetchone()
    total_income = result[0] or 0
    total_expenses = abs(result[1] or 0)
    total_transactions = result[2] or 0
    
    # Статистика по месяцам
    cur.execute('''
        SELECT 
            strftime('%Y-%m', date) as month,
            SUM(CASE WHEN amount > 0 THEN amount ELSE 0 END) as monthly_income,
            SUM(CASE WHEN amount < 0 THEN amount ELSE 0 END) as monthly_expenses
        FROM transactions 
        WHERE family_id = ?
        GROUP BY month
        ORDER BY month DESC
        LIMIT 3
    ''', (family_id,))
    
    monthly_stats = cur.fetchall()
    
    # Топ категории расходов
    cur.execute('''
        SELECT category, SUM(amount), COUNT(*)
        FROM transactions 
        WHERE family_id = ? AND amount < 0
        GROUP BY category 
        ORDER BY SUM(amount)
        LIMIT 5
    ''', (family_id,))
    
    top_expenses = cur.fetchall()
    
    conn.close()
    
    # Формируем сообщение
    stats_text = f"📊 **Статистика семьи: {family_name}**\n\n"
    stats_text += f"💰 **Общие показатели:**\n"
    stats_text += f"• Доходы: {total_income:.2f} руб.\n"
    stats_text += f"• Расходы: {total_expenses:.2f} руб.\n"
    stats_text += f"• Баланс: {total_income - total_expenses:.2f} руб.\n"
    stats_text += f"• Всего операций: {total_transactions}\n\n"
    
    if monthly_stats:
        stats_text += f"📅 **Последние 3 месяца:**\n"
        for month, income, expenses in monthly_stats:
            month_name = datetime.strptime(month, "%Y-%m").strftime("%B %Y")
            stats_text += f"• {month_name}: +{income or 0:.0f} / -{abs(expenses or 0):.0f} руб.\n"
        stats_text += "\n"
    
    if top_expenses:
        stats_text += f"📈 **Топ категории расходов:**\n"
        for category, amount, count in top_expenses:
            stats_text += f"• {category}: {abs(amount):.0f} руб. ({count} операций)\n"
    
    await update.message.reply_text(stats_text, parse_mode='Markdown')

Эвелинка, [23.10.2025 0:39]
async def smart_analysis(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Умный анализ финансов"""
    user_id = update.effective_user.id
    family = get_user_family(user_id)
    
    if not family:
        await update.message.reply_text("❌ Сначала создайте или присоединитесь к семье!")
        return
    
    family_id, family_name, family_code = family
    
    # Показываем, что бот анализирует
    thinking_msg = await update.message.reply_text("🧠 Анализирую ваши финансы...")
    
    try:
        # Получаем данные для анализа
        financial_data = get_financial_analysis(family_id)
        
        # Генерируем персонализированные советы
        advice = generate_personalized_advice(financial_data, family_name)
        
        # Удаляем сообщение "Анализирую..."
        await thinking_msg.delete()
        
        await update.message.reply_text(advice, parse_mode='Markdown')
        
    except Exception as e:
        await thinking_msg.delete()
        await update.message.reply_text(
            "❌ Произошла ошибка при анализе данных. "
            "Убедитесь, что у вас есть добавленные операции."
        )

async def family_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Информация о семье"""
    user_id = update.effective_user.id
    family = get_user_family(user_id)
    
    if not family:
        await update.message.reply_text("❌ Сначала создайте или присоединитесь к семье!")
        return
    
    family_id, family_name, family_code = family
    
    conn = sqlite3.connect('family_finance.db')
    cur = conn.cursor()
    
    # Получаем список участников
    cur.execute('''
        SELECT user_name, join_date 
        FROM family_members 
        WHERE family_id = ?
        ORDER BY join_date
    ''', (family_id,))
    
    members = cur.fetchall()
    
    # Получаем количество операций
    cur.execute('SELECT COUNT(*) FROM transactions WHERE family_id = ?', (family_id,))
    transaction_count = cur.fetchone()[0]
    
    conn.close()
    
    info_text = f"👥 **Информация о семье**\n\n"
    info_text += f"🏠 **Название: {family_name}\n"
    info_text += f"🔑 Код приглашения: `{family_code}`\n"
    info_text += f"📊 Всего операций: {transaction_count}\n\n"
    
    info_text += f"👨‍👩‍👧‍👦 **Участники ({len(members)}):**\n"
    for i, (user_name, join_date) in enumerate(members, 1):
        join_date_str = datetime.fromisoformat(join_date).strftime("%d.%m.%Y")
        info_text += f"{i}. {user_name} (с {join_date_str})\n"
    
    info_text += f"\n💡 **Чтобы пригласить новых участников:**\n"
    info_text += f"Отправьте им код: `{family_code}`\n"
    info_text += f"Или команду: /join {family_code}"
    
    await update.message.reply_text(info_text, parse_mode='Markdown')

# ==================== ЗАПУСК БОТА ====================

def main():
    """Запуск бота"""
    application = Application.builder().token(TOKEN).build()
    
    # Обработчики команд
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("create_family", create_family))
    application.add_handler(CommandHandler("join", join_family))
    application.add_handler(CommandHandler("add", add_transaction))
    application.add_handler(CommandHandler("stats", family_stats))
    application.add_handler(CommandHandler("family_stats", family_stats))
    application.add_handler(CommandHandler("smart_analysis", smart_analysis))
    application.add_handler(CommandHandler("ai", smart_analysis))
    application.add_handler(CommandHandler("advice", family_advice))
    application.add_handler(CommandHandler("family_info", family_info))
    
    # Обработчик текстовых сообщений (кнопки)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_buttons))
    
    # Запуск бота
    print("🤖 Бот запущен...")
    application.run_polling()

if name == "main":
    main()