import math
import secrets
from datetime import datetime, timedelta

def calculate_compound_interest(principal, rate, time, compounding_freq=1):
    """Расчет сложных процентов по формуле из учебника: C_n = C_0 * (1 + i)^n"""
    rate_decimal = rate / 100
    n = compounding_freq * time
    amount = principal * (1 + rate_decimal / compounding_freq) ** n
    return amount

def calculate_mortgage_payment(principal, annual_rate, years):
    """Расчет аннуитетного платежа по ипотеке"""
    monthly_rate = annual_rate / 100 / 12
    n = years * 12
    if monthly_rate == 0:
        return principal / n
    payment = principal * (monthly_rate * (1 + monthly_rate) ** n) / ((1 + monthly_rate) ** n - 1)
    return payment

def calculate_inflation_impact(amount, inflation_rate, years):
    """Расчет влияния инфляции на покупательную способность"""
    future_value = amount * (1 + inflation_rate / 100) ** years
    return future_value

def calculate_roi(investment, profit):
    """Расчет рентабельности инвестиций"""
    return (profit / investment) * 100 if investment != 0 else 0

def calculate_scenarios(goal_amount, years, monthly_income=0, current_savings=0):
    """Рассчитывает три сценария достижения финансовой цели"""
    scenarios = []

    # 🔴 Сценарий 1: Консервативный (только вклад)
    conservative_rate = 0.06  # 6% годовых
    months = years * 12

    future_value_needed = goal_amount
    if conservative_rate > 0 and months > 0:
        monthly_rate = conservative_rate / 12
        conservative_monthly = future_value_needed * monthly_rate / ((1 + monthly_rate) ** months - 1)
    else:
        conservative_monthly = (goal_amount - current_savings) / months

    scenarios.append({
        'type': 'conservative',
        'name': 'Максимальная экономия',
        'emoji': '🔴',
        'description': 'Копим только на вкладе',
        'monthly_payment': conservative_monthly,
        'risk': 'Низкий',
        'success_probability': 'Высокая'
    })

    # 🟡 Сценарий 2: Сбалансированный (смешанный)
    balanced_rate = 0.10  # 10% годовых в среднем
    monthly_rate = balanced_rate / 12
    balanced_monthly = future_value_needed * monthly_rate / ((1 + monthly_rate) ** months - 1)

    scenarios.append({
        'type': 'balanced',
        'name': 'Умеренный рост',
        'emoji': '🟡',
        'description': 'Инвестируем часть средств',
        'monthly_payment': balanced_monthly,
        'risk': 'Умеренный',
        'success_probability': 'Средняя'
    })

    # 🟢 Сценарий 3: Агрессивный (инвестиции)
    aggressive_rate = 0.15  # 15% годовых
    monthly_rate = aggressive_rate / 12
    aggressive_monthly = future_value_needed * monthly_rate / ((1 + monthly_rate) ** months - 1)

    scenarios.append({
        'type': 'aggressive',
        'name': 'Агрессивный план',
        'emoji': '🟢',
        'description': 'Ставка на высокий доход',
        'monthly_payment': aggressive_monthly,
        'risk': 'Высокий',
        'success_probability': 'Высокая*'
    })

    return scenarios