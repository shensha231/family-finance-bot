# states/family.py
from aiogram.fsm.state import StatesGroup, State

class CreateFamilyStates(StatesGroup):
    """Состояния для создания семьи"""
    waiting_for_family_name = State()      # Ожидание названия семьи
    waiting_for_family_budget = State()    # Ожидание начального бюджета
    waiting_for_currency = State()         # Ожидание валюты
    waiting_for_confirmation = State()     # Ожидание подтверждения