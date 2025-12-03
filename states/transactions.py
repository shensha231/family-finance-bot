# states/transactions.py
from aiogram.fsm.state import StatesGroup, State

class AddIncomeStates(StatesGroup):
    """Состояния для добавления дохода"""
    waiting_for_amount = State()      # Ожидание суммы
    waiting_for_category = State()    # Ожидание категории
    waiting_for_description = State() # Ожидание описания

class AddExpenseStates(StatesGroup):
    """Состояния для добавления расхода"""
    waiting_for_amount = State()      # Ожидание суммы
    waiting_for_category = State()    # Ожидание категории
    waiting_for_description = State() # Ожидание описания

class RecurringPaymentStates(StatesGroup):
    """Состояния для регулярных платежей"""
    waiting_for_amount = State()
    waiting_for_category = State()
    waiting_for_frequency = State()
    waiting_for_description = State()

class CategoryStates(StatesGroup):
    """Состояния для управления категориями"""
    waiting_for_category_name = State()
    waiting_for_category_type = State()