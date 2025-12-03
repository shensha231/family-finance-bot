"""
AI сервис на базе DeepSeek для финансового бота
"""
import aiohttp
import json
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
from config.settings import settings
from config.constants import AI_MAX_TOKENS, AI_TEMPERATURE

logger = logging.getLogger(__name__)

class DeepSeekAIService:
    """
    Сервис для работы с DeepSeek API
    Используется для финансовых советов и анализа
    """

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.DEEPSEEK_API_KEY
        self.base_url = settings.DEEPSEEK_BASE_URL
        self.model = settings.DEEPSEEK_MODEL
        self.enabled = bool(self.api_key)

        if not self.enabled:
            logger.warning("DeepSeek API ключ не установлен. AI функционал будет ограничен.")

    async def _make_request(self, messages: List[Dict], temperature: float = 0.7) -> Optional[str]:
        """Выполнить запрос к API"""
        if not self.enabled:
            return "AI сервис временно недоступен. Установите API ключ в настройках."

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": self.model,
            "messages": messages,
            "max_tokens": AI_MAX_TOKENS,
            "temperature": temperature,
            "stream": False
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=30
                ) as response:

                    if response.status == 200:
                        data = await response.json()
                        return data.get("choices", [{}])[0].get("message", {}).get("content", "")
                    else:
                        error_text = await response.text()
                        logger.error(f"DeepSeek API error {response.status}: {error_text}")
                        return None

        except aiohttp.ClientError as e:
            logger.error(f"Connection error: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return None

    async def get_financial_advice(self, user_data: Dict[str, Any]) -> str:
        """
        Получить персонализированный финансовый совет

        Args:
            user_data: Данные пользователя (доходы, расходы, цели и т.д.)

        Returns:
            Строка с финансовым советом
        """
        prompt = self._create_financial_prompt(user_data)

        messages = [
            {
                "role": "system",
                "content": """Ты опытный финансовый консультант с 10-летним стажем. 
                Твоя задача - помогать людям управлять личными и семейными финансами.
                
                Правила:
                1. Отвечай только на русском языке
                2. Будь конкретным и практичным
                3. Используй эмодзи для наглядности
                4. Давай реальные цифры и проценты
                5. Будь дружелюбным и поддерживающим
                
                Формат ответа:
                • Используй списки
                • Выделяй главное жирным
                • Добавляй практические советы
                • Указывай конкретные шаги"""
            },
            {
                "role": "user",
                "content": prompt
            }
        ]

        response = await self._make_request(messages, temperature=AI_TEMPERATURE)

        if response:
            return response
        else:
            return self._get_fallback_advice(user_data)

    def _create_financial_prompt(self, user_data: Dict[str, Any]) -> str:
        """Создать промпт для финансового совета"""
        income = user_data.get('income', 0)
        expenses = user_data.get('expenses', 0)
        savings = user_data.get('savings', 0)
        goals = user_data.get('goals', [])
        debts = user_data.get('debts', 0)
        family_size = user_data.get('family_size', 1)

        prompt = f"""
        Проанализируй финансовую ситуацию пользователя и дай практические советы:
        
        📊 ОСНОВНЫЕ ПОКАЗАТЕЛИ:
        • Ежемесячный доход: {income:,} руб.
        • Ежемесячные расходы: {expenses:,} руб.
        • Накопления: {savings:,} руб.
        • Долги/кредиты: {debts:,} руб.
        • Размер семьи: {family_size} чел.
        • Финансовые цели: {', '.join(goals) if goals else 'не указаны'}
        
        📈 РАСЧЕТЫ:
        • Свободные средства: {income - expenses:,} руб./мес
        • Норма сбережений: {(income - expenses) / income * 100 if income > 0 else 0:.1f}%
        • Отношение долга к доходу: {debts / income * 100 if income > 0 else 0:.1f}%
        
        🎯 ЗАДАНИЕ:
        Дай 5 конкретных рекомендаций по:
        1. Оптимизации расходов (где можно сэкономить)
        2. Увеличению доходов (возможные источники)
        3. Управлению долгами (если есть)
        4. Накоплению на цели
        5. Инвестированию свободных средств
        
        💡 ТРЕБОВАНИЯ:
        • Будь максимально конкретным
        • Предлагай реальные цифры и проценты
        • Учитывай размер семьи
        • Упомяни про резервный фонд
        • Добавь мотивационные элементы
        """

        return prompt

    def _get_fallback_advice(self, user_data: Dict[str, Any]) -> str:
        """Резервный совет если API недоступно"""
        income = user_data.get('income', 0)
        expenses = user_data.get('expenses', 0)
        savings = user_data.get('savings', 0)

        advice = "💡 *Базовые финансовые принципы:*\n\n"

        # Основные принципы
        principles = [
            "📊 **Правило 50/30/20:** 50% на нужды, 30% на желания, 20% на сбережения",
            "💰 **Создайте резервный фонд** на 3-6 месяцев расходов",
            "🎯 **Ставьте SMART-цели:** Конкретные, Измеримые, Достижимые, Релевантные, Ограниченные по времени",
            "📱 **Используйте финансовые приложения** для учета и контроля",
            "🏦 **Диверсифицируйте накопления:** часть на счете, часть в инвестициях"
        ]

        for principle in principles:
            advice += f"• {principle}\n"

        # Персонализированные рекомендации
        if expenses > income * 0.7:
            advice += f"\n⚠️ *Внимание:* Расходы ({expenses:,} руб.) превышают 70% дохода. Рекомендуется оптимизировать траты.\n"

        if savings < expenses * 3:
            advice += f"\n📈 *Рекомендация:* Создайте резервный фонд минимум на 3 месяца расходов ({expenses * 3:,} руб.)\n"

        if income - expenses > income * 0.2:
            advice += f"\n✅ *Отлично!* Вы откладываете более 20% дохода. Рассмотрите инвестиционные инструменты.\n"

        return advice

    async def categorize_transaction(self, description: str, amount: float) -> str:
        """Автоматическая категоризация транзакции"""
        prompt = f"""
        Определи категорию для этой транзакции:
        
        Описание: "{description}"
        Сумма: {amount} руб.
        
        Выбери ОДНУ категорию из списка:
        • Продукты (еда, напитки)
        • Транспорт (бензин, такси, общественный транспорт)
        • Жилье (аренда, коммуналка, ипотека)
        • Развлечения (кино, рестораны, хобби)
        • Здоровье (лекарства, врачи, спорт)
        • Образование (курсы, книги)
        • Одежда (одежда, обувь, аксессуары)
        • Связь (интернет, телефон)
        • Подарки (подарки, благотворительность)
        • Накопления (вклады, инвестиции)
        • Доход (зарплата, фриланс, инвестиции)
        • Другое (все остальное)
        
        Ответ дай ТОЛЬКО названием категории, без пояснений.
        """

        messages = [
            {
                "role": "system",
                "content": "Ты помощник для категоризации финансовых транзакций. Отвечай только названием категории."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]

        response = await self._make_request(messages, temperature=0.3)

        if response:
            # Очищаем ответ
            response = response.strip().replace('•', '').replace('-', '').strip()
            return response if len(response) < 50 else "Другое"

        return "Другое"

    async def analyze_spending_patterns(self, transactions: List[Dict]) -> str:
        """Анализ паттернов расходов"""
        if not transactions:
            return "Недостаточно данных для анализа"

        total_spent = sum(t.get('amount', 0) for t in transactions)
        avg_transaction = total_spent / len(transactions) if transactions else 0

        prompt = f"""
        Проанализируй паттерны расходов на основе этих транзакций:
        
        Всего транзакций: {len(transactions)}
        Общая сумма: {total_spent:,} руб.
        Средний чек: {avg_transaction:,.2f} руб.
        
        Транзакции (первые 20):
        {json.dumps(transactions[:20], ensure_ascii=False, indent=2)}
        
        Проанализируй и выдели:
        1. Основные категории расходов
        2. Время наибольших трат (утро/день/вечер)
        3. Необычные или крупные покупки
        4. Потенциальные возможности для экономии
        5. Рекомендации по оптимизации
        
        Формат ответа: структурированный список с эмодзи.
        """

        messages = [
            {
                "role": "system",
                "content": "Ты финансовый аналитик. Анализируй паттерны расходов и давай конкретные рекомендации."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]

        response = await self._make_request(messages)
        return response or "Анализ временно недоступен"

    async def generate_budget_plan(self, income: float, expenses: Dict[str, float], goals: List[str]) -> str:
        """Генерация плана бюджета"""
        prompt = f"""
        Создай детальный план бюджета:
        
        📥 ДОХОДЫ:
        • Ежемесячный доход: {income:,} руб.
        
        📤 РАСХОДЫ:
        {json.dumps(expenses, ensure_ascii=False, indent=2)}
        
        🎯 ЦЕЛИ:
        • {chr(10).join(f'- {goal}' for goal in goals) if goals else 'Цели не указаны'}
        
        📝 ЗАДАНИЕ:
        Создай детальный бюджетный план на месяц включающий:
        1. Распределение по категориям (в процентах и рублях)
        2. План накоплений на цели
        3. Рекомендации по оптимизации
        4. Контрольные точки (checkpoints)
        5. Мотивационные элементы
        
        Формат: таблица с категориями и суммами + пояснения.
        """

        messages = [
            {
                "role": "system",
                "content": "Ты финансовый планировщик. Создавай детальные и реалистичные бюджетные планы."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]

        response = await self._make_request(messages)
        return response or "План бюджета временно недоступен"

    async def answer_financial_question(self, question: str, context: Optional[Dict] = None) -> str:
        """Ответ на финансовый вопрос"""
        context_text = ""
        if context:
            context_text = f"\nКонтекст:\n{json.dumps(context, ensure_ascii=False)}"

        prompt = f"""
        Вопрос пользователя: {question}
        {context_text}
        
        Ответь как финансовый эксперт:
        1. Дай четкий и понятный ответ
        2. Приведи примеры если нужно
        3. Упомяни риски если есть
        4. Дай практические рекомендации
        5. Будь дружелюбным и поддерживающим
        """

        messages = [
            {
                "role": "system",
                "content": """Ты финансовый консультант. Отвечай на вопросы о:
                - Личных финансах
                - Бюджетировании
                - Накоплениях
                - Инвестициях
                - Кредитах и долгах
                - Семейном бюджете
                - Финансовом планировании
                
                Если вопрос не по финансам, вежливо откажись отвечать."""
            },
            {
                "role": "user",
                "content": prompt
            }
        ]

        response = await self._make_request(messages)
        return response or "Не могу ответить на вопрос сейчас. Попробуйте позже."