# bot/core/states.py
from aiogram.fsm.state import State, StatesGroup


class TransactionStates(StatesGroup):
    """Состояния для добавления транзакции"""
    waiting_for_amount = State()      # Ожидание суммы
    waiting_for_category = State()    # Ожидание категории
    waiting_for_description = State() # Ожидание описания
    waiting_for_date = State()        # Ожидание даты (опционально)


class IncomeStates(StatesGroup):
    """Состояния для добавления дохода"""
    waiting_for_amount = State()
    waiting_for_category = State()
    waiting_for_description = State()


class ExpenseStates(StatesGroup):
    """Состояния для добавления расхода"""
    waiting_for_amount = State()
    waiting_for_category = State()
    waiting_for_description = State()