# handlers/transactions_handlers.py
from aiogram import Router, F
from aiogram.filters import Command, StateFilter
from aiogram.types import Message, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter
import logging
from decimal import Decimal
import re

from bot.keyboards import (
    get_main_menu_keyboard,
    get_transactions_menu_keyboard
)
from states.transactions import AddIncomeStates, AddExpenseStates

logger = logging.getLogger(__name__)
router = Router()


# ========== Р’РЎРџРћРњРћР“РђРўР•Р›Р¬РќР«Р• Р¤РЈРќРљР¦РР ==========

def format_amount(amount_str: str) -> Decimal:
    """Р¤РѕСЂРјР°С‚РёСЂРѕРІР°РЅРёРµ СЃСѓРјРјС‹ СЃ СѓС‡РµС‚РѕРј СЂР°Р·РЅС‹С… С„РѕСЂРјР°С‚РѕРІ РІРІРѕРґР°"""
    try:
        # Р—Р°РјРµРЅСЏРµРј Р·Р°РїСЏС‚С‹Рµ РЅР° С‚РѕС‡РєРё РґР»СЏ РґРµСЃСЏС‚РёС‡РЅС‹С…
        cleaned = amount_str.replace(',', '.').replace(' ', '')

        # РЈРґР°Р»СЏРµРј РІСЃРµ РєСЂРѕРјРµ С†РёС„СЂ Рё С‚РѕС‡РєРё
        cleaned = re.sub(r'[^\d.]', '', cleaned)

        if not cleaned:
            raise ValueError("РџСѓСЃС‚Р°СЏ СЃСѓРјРјР°")

        amount = Decimal(cleaned)
        if amount <= 0:
            raise ValueError("РЎСѓРјРјР° РґРѕР»Р¶РЅР° Р±С‹С‚СЊ РїРѕР»РѕР¶РёС‚РµР»СЊРЅРѕР№")

        return amount
    except Exception as e:
        logger.error(f"РћС€РёР±РєР° С„РѕСЂРјР°С‚РёСЂРѕРІР°РЅРёСЏ СЃСѓРјРјС‹ {amount_str}: {e}")
        raise


def get_category_keyboard(categories: list) -> str:
    """РЎРѕР·РґР°С‚СЊ РєР»Р°РІРёР°С‚СѓСЂСѓ РєР°С‚РµРіРѕСЂРёР№"""
    keyboard_text = ""
    for i, category in enumerate(categories, 1):
        keyboard_text += f"{i}. {category}\n"
    return keyboard_text


# РџСЂРµРґРѕРїСЂРµРґРµР»РµРЅРЅС‹Рµ РєР°С‚РµРіРѕСЂРёРё (РїРѕР·Р¶Рµ РјРѕР¶РЅРѕ Р·Р°РіСЂСѓР¶Р°С‚СЊ РёР· Р‘Р”)
INCOME_CATEGORIES = ["Р—Р°СЂРїР»Р°С‚Р°", "Р¤СЂРёР»Р°РЅСЃ", "РРЅРІРµСЃС‚РёС†РёРё", "РџРѕРґР°СЂРѕРє", "Р’РѕР·РІСЂР°С‚ РґРѕР»РіР°", "РџСЂРѕС‡РёР№ РґРѕС…РѕРґ"]
EXPENSE_CATEGORIES = ["РџСЂРѕРґСѓРєС‚С‹", "РўСЂР°РЅСЃРїРѕСЂС‚", "Р–РљРҐ", "Р Р°Р·РІР»РµС‡РµРЅРёСЏ", "РћРґРµР¶РґР°", "Р—РґРѕСЂРѕРІСЊРµ", "РћР±СЂР°Р·РѕРІР°РЅРёРµ",
                      "РџСЂРѕС‡РёРµ СЂР°СЃС…РѕРґС‹"]


# ========== РќРђР’РР“РђР¦РРЇ ==========

@router.message(F.text == "рџ’ј РўСЂР°РЅР·Р°РєС†РёРё")
async def show_transactions_menu(message: Message, state: FSMContext):
    """РџРѕРєР°Р·Р°С‚СЊ РјРµРЅСЋ С‚СЂР°РЅР·Р°РєС†РёР№"""
    await state.clear()  # РћС‡РёС‰Р°РµРј СЃРѕСЃС‚РѕСЏРЅРёРµ
    await message.answer(
        "рџ’ј *РЈРїСЂР°РІР»РµРЅРёРµ С‚СЂР°РЅР·Р°РєС†РёСЏРјРё*\n\n"
        "Р’С‹Р±РµСЂРёС‚Рµ РґРµР№СЃС‚РІРёРµ:",
        reply_markup=get_transactions_menu_keyboard(),
        parse_mode="Markdown"
    )


@router.message(F.text == "в¬…пёЏ РќР°Р·Р°Рґ")
async def back_to_main_from_transactions(message: Message, state: FSMContext):
    """Р’РµСЂРЅСѓС‚СЊСЃСЏ РІ РіР»Р°РІРЅРѕРµ РјРµРЅСЋ"""
    await state.clear()
    await message.answer(
        "рџЏ  *Р“Р»Р°РІРЅРѕРµ РјРµРЅСЋ*\n\n"
        "Р’С‹Р±РµСЂРёС‚Рµ СЂР°Р·РґРµР»:",
        reply_markup=get_main_menu_keyboard(),
        parse_mode="Markdown"
    )


# ========== Р”РћР‘РђР’Р›Р•РќРР• Р”РћРҐРћР”Рђ (FSM) ==========

@router.message(F.text == "рџ’µ Р”РѕР±Р°РІРёС‚СЊ РґРѕС…РѕРґ")
async def start_add_income(message: Message, state: FSMContext):
    """РќР°С‡Р°Р»Рѕ РґРѕР±Р°РІР»РµРЅРёСЏ РґРѕС…РѕРґР°"""
    await state.set_state(AddIncomeStates.waiting_for_amount)
    await message.answer(
        "рџ’° *Р”РѕР±Р°РІР»РµРЅРёРµ РґРѕС…РѕРґР°*\n\n"
        "рџ“ќ *РЁР°Рі 1 РёР· 3: Р’РІРµРґРёС‚Рµ СЃСѓРјРјСѓ*\n\n"
        "Р’РІРµРґРёС‚Рµ СЃСѓРјРјСѓ РІ СЂСѓР±Р»СЏС…:\n"
        "РџСЂРёРјРµСЂС‹: 15000, 2500.50, 100000\n\n"
        "рџ’Ў РњРѕР¶РЅРѕ РёСЃРїРѕР»СЊР·РѕРІР°С‚СЊ С‚РѕС‡РєСѓ РёР»Рё Р·Р°РїСЏС‚СѓСЋ",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove()  # РЈР±РёСЂР°РµРј РєР»Р°РІРёР°С‚СѓСЂСѓ РґР»СЏ РІРІРѕРґР°
    )


@router.message(StateFilter(AddIncomeStates.waiting_for_amount))
async def process_income_amount(message: Message, state: FSMContext):
    """РћР±СЂР°Р±РѕС‚РєР° СЃСѓРјРјС‹ РґРѕС…РѕРґР°"""
    try:
        amount = format_amount(message.text)

        # РЎРѕС…СЂР°РЅСЏРµРј СЃСѓРјРјСѓ РІ СЃРѕСЃС‚РѕСЏРЅРёРё
        await state.update_data(amount=amount)

        # РџРµСЂРµС…РѕРґРёРј Рє РІС‹Р±РѕСЂСѓ РєР°С‚РµРіРѕСЂРёРё
        await state.set_state(AddIncomeStates.waiting_for_category)

        await message.answer(
            f"рџ’° *РЎСѓРјРјР°:* {amount:,.2f} СЂСѓР±.\n\n"
            f"рџЏ·пёЏ *РЁР°Рі 2 РёР· 3: Р’С‹Р±РµСЂРёС‚Рµ РєР°С‚РµРіРѕСЂРёСЋ*\n\n"
            f"Р’С‹Р±РµСЂРёС‚Рµ РєР°С‚РµРіРѕСЂРёСЋ РґРѕС…РѕРґР°:\n\n"
            f"{get_category_keyboard(INCOME_CATEGORIES)}\n"
            f"РР»Рё РІРІРµРґРёС‚Рµ СЃРІРѕСЋ РєР°С‚РµРіРѕСЂРёСЋ",
            parse_mode="Markdown"
        )

    except ValueError as e:
        await message.answer(
            "вќЊ *РћС€РёР±РєР°!*\n\n"
            "РџРѕР¶Р°Р»СѓР№СЃС‚Р°, РІРІРµРґРёС‚Рµ РєРѕСЂСЂРµРєС‚РЅСѓСЋ СЃСѓРјРјСѓ:\n"
            "РџСЂРёРјРµСЂС‹: 15000, 2500.50, 100000",
            parse_mode="Markdown"
        )


@router.message(StateFilter(AddIncomeStates.waiting_for_category))
async def process_income_category(message: Message, state: FSMContext):
    """РћР±СЂР°Р±РѕС‚РєР° РєР°С‚РµРіРѕСЂРёРё РґРѕС…РѕРґР°"""
    category = message.text.strip()

    # РџСЂРѕРІРµСЂСЏРµРј, РІС‹Р±СЂР°РЅР° Р»Рё РєР°С‚РµРіРѕСЂРёСЏ РёР· СЃРїРёСЃРєР° РїРѕ РЅРѕРјРµСЂСѓ
    if category.isdigit() and 1 <= int(category) <= len(INCOME_CATEGORIES):
        category = INCOME_CATEGORIES[int(category) - 1]

    # РЎРѕС…СЂР°РЅСЏРµРј РєР°С‚РµРіРѕСЂРёСЋ РІ СЃРѕСЃС‚РѕСЏРЅРёРё
    await state.update_data(category=category)

    # РџРµСЂРµС…РѕРґРёРј Рє РѕРїРёСЃР°РЅРёСЋ
    await state.set_state(AddIncomeStates.waiting_for_description)

    data = await state.get_data()

    await message.answer(
        f"рџ’° *РЎСѓРјРјР°:* {data['amount']:,.2f} СЂСѓР±.\n"
        f"рџЏ·пёЏ *РљР°С‚РµРіРѕСЂРёСЏ:* {category}\n\n"
        f"рџ“ќ *РЁР°Рі 3 РёР· 3: Р’РІРµРґРёС‚Рµ РѕРїРёСЃР°РЅРёРµ*\n\n"
        f"Р’РІРµРґРёС‚Рµ РѕРїРёСЃР°РЅРёРµ РґРѕС…РѕРґР°:\n"
        f"РџСЂРёРјРµСЂС‹: Р—Р°СЂРїР»Р°С‚Р° Р·Р° СЏРЅРІР°СЂСЊ, Р¤СЂРёР»Р°РЅСЃ РїСЂРѕРµРєС‚, Р”РёРІРёРґРµРЅРґС‹\n\n"
        f"РР»Рё РѕС‚РїСЂР°РІСЊС‚Рµ 'РџСЂРѕРїСѓСЃС‚РёС‚СЊ' РґР»СЏ СЃРѕС…СЂР°РЅРµРЅРёСЏ Р±РµР· РѕРїРёСЃР°РЅРёСЏ",
        parse_mode="Markdown"
    )


@router.message(StateFilter(AddIncomeStates.waiting_for_description))
async def process_income_description(message: Message, state: FSMContext):
    """РћР±СЂР°Р±РѕС‚РєР° РѕРїРёСЃР°РЅРёСЏ РґРѕС…РѕРґР° Рё СЃРѕС…СЂР°РЅРµРЅРёРµ"""
    description = message.text.strip()

    if description.lower() == 'РїСЂРѕРїСѓСЃС‚РёС‚СЊ':
        description = "Р‘РµР· РѕРїРёСЃР°РЅРёСЏ"

    # РџРѕР»СѓС‡Р°РµРј РІСЃРµ РґР°РЅРЅС‹Рµ РёР· СЃРѕСЃС‚РѕСЏРЅРёСЏ
    data = await state.get_data()
    amount = data['amount']
    category = data['category']

    # Р—Р”Р•РЎР¬ Р‘РЈР”Р•Рў РЎРћРҐР РђРќР•РќРР• Р’ Р‘РђР—РЈ Р”РђРќРќР«РҐ
    # TODO: Р”РѕР±Р°РІРёС‚СЊ СЃРѕС…СЂР°РЅРµРЅРёРµ РІ Р‘Р”

    # РћС‡РёС‰Р°РµРј СЃРѕСЃС‚РѕСЏРЅРёРµ
    await state.clear()

    await message.answer(
        "вњ… *Р”РѕС…РѕРґ СѓСЃРїРµС€РЅРѕ РґРѕР±Р°РІР»РµРЅ!*\n\n"
        f"рџ’° *РЎСѓРјРјР°:* {amount:,.2f} СЂСѓР±.\n"
        f"рџЏ·пёЏ *РљР°С‚РµРіРѕСЂРёСЏ:* {category}\n"
        f"рџ“ќ *РћРїРёСЃР°РЅРёРµ:* {description}\n\n"
        f"рџ’ѕ Р”Р°РЅРЅС‹Рµ СЃРѕС…СЂР°РЅРµРЅС‹ РІ СЃРёСЃС‚РµРјРµ",
        parse_mode="Markdown",
        reply_markup=get_transactions_menu_keyboard()
    )

    logger.info(f"Р”РѕР±Р°РІР»РµРЅ РґРѕС…РѕРґ: {amount} СЂСѓР±, РєР°С‚РµРіРѕСЂРёСЏ: {category}, РѕРїРёСЃР°РЅРёРµ: {description}")


# ========== Р”РћР‘РђР’Р›Р•РќРР• Р РђРЎРҐРћР”Рђ (FSM) ==========

@router.message(F.text == "рџ’ё Р”РѕР±Р°РІРёС‚СЊ СЂР°СЃС…РѕРґ")
async def start_add_expense(message: Message, state: FSMContext):
    """РќР°С‡Р°Р»Рѕ РґРѕР±Р°РІР»РµРЅРёСЏ СЂР°СЃС…РѕРґР°"""
    await state.set_state(AddExpenseStates.waiting_for_amount)
    await message.answer(
        "рџ’і *Р”РѕР±Р°РІР»РµРЅРёРµ СЂР°СЃС…РѕРґР°*\n\n"
        "рџ“ќ *РЁР°Рі 1 РёР· 3: Р’РІРµРґРёС‚Рµ СЃСѓРјРјСѓ*\n\n"
        "Р’РІРµРґРёС‚Рµ СЃСѓРјРјСѓ РІ СЂСѓР±Р»СЏС…:\n"
        "РџСЂРёРјРµСЂС‹: 1500, 250.50, 5000\n\n"
        "рџ’Ў РњРѕР¶РЅРѕ РёСЃРїРѕР»СЊР·РѕРІР°С‚СЊ С‚РѕС‡РєСѓ РёР»Рё Р·Р°РїСЏС‚СѓСЋ",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove()
    )


@router.message(StateFilter(AddExpenseStates.waiting_for_amount))
async def process_expense_amount(message: Message, state: FSMContext):
    """РћР±СЂР°Р±РѕС‚РєР° СЃСѓРјРјС‹ СЂР°СЃС…РѕРґР°"""
    try:
        amount = format_amount(message.text)

        await state.update_data(amount=amount)
        await state.set_state(AddExpenseStates.waiting_for_category)

        await message.answer(
            f"рџ’і *РЎСѓРјРјР°:* {amount:,.2f} СЂСѓР±.\n\n"
            f"рџЏ·пёЏ *РЁР°Рі 2 РёР· 3: Р’С‹Р±РµСЂРёС‚Рµ РєР°С‚РµРіРѕСЂРёСЋ*\n\n"
            f"Р’С‹Р±РµСЂРёС‚Рµ РєР°С‚РµРіРѕСЂРёСЋ СЂР°СЃС…РѕРґР°:\n\n"
            f"{get_category_keyboard(EXPENSE_CATEGORIES)}\n"
            f"РР»Рё РІРІРµРґРёС‚Рµ СЃРІРѕСЋ РєР°С‚РµРіРѕСЂРёСЋ",
            parse_mode="Markdown"
        )

    except ValueError as e:
        await message.answer(
            "вќЊ *РћС€РёР±РєР°!*\n\n"
            "РџРѕР¶Р°Р»СѓР№СЃС‚Р°, РІРІРµРґРёС‚Рµ РєРѕСЂСЂРµРєС‚РЅСѓСЋ СЃСѓРјРјСѓ:\n"
            "РџСЂРёРјРµСЂС‹: 1500, 250.50, 5000",
            parse_mode="Markdown"
        )


@router.message(StateFilter(AddExpenseStates.waiting_for_category))
async def process_expense_category(message: Message, state: FSMContext):
    """РћР±СЂР°Р±РѕС‚РєР° РєР°С‚РµРіРѕСЂРёРё СЂР°СЃС…РѕРґР°"""
    category = message.text.strip()

    if category.isdigit() and 1 <= int(category) <= len(EXPENSE_CATEGORIES):
        category = EXPENSE_CATEGORIES[int(category) - 1]

    await state.update_data(category=category)
    await state.set_state(AddExpenseStates.waiting_for_description)

    data = await state.get_data()

    await message.answer(
        f"рџ’і *РЎСѓРјРјР°:* {data['amount']:,.2f} СЂСѓР±.\n"
        f"рџЏ·пёЏ *РљР°С‚РµРіРѕСЂРёСЏ:* {category}\n\n"
        f"рџ“ќ *РЁР°Рі 3 РёР· 3: Р’РІРµРґРёС‚Рµ РѕРїРёСЃР°РЅРёРµ*\n\n"
        f"Р’РІРµРґРёС‚Рµ РѕРїРёСЃР°РЅРёРµ СЂР°СЃС…РѕРґР°:\n"
        f"РџСЂРёРјРµСЂС‹: РџРѕРєСѓРїРєР° РїСЂРѕРґСѓРєС‚РѕРІ, РћРїР»Р°С‚Р° Р–РљРҐ, Р‘РµРЅР·РёРЅ\n\n"
        f"РР»Рё РѕС‚РїСЂР°РІСЊС‚Рµ 'РџСЂРѕРїСѓСЃС‚РёС‚СЊ' РґР»СЏ СЃРѕС…СЂР°РЅРµРЅРёСЏ Р±РµР· РѕРїРёСЃР°РЅРёСЏ",
        parse_mode="Markdown"
    )


@router.message(StateFilter(AddExpenseStates.waiting_for_description))
async def process_expense_description(message: Message, state: FSMContext):
    """РћР±СЂР°Р±РѕС‚РєР° РѕРїРёСЃР°РЅРёСЏ СЂР°СЃС…РѕРґР° Рё СЃРѕС…СЂР°РЅРµРЅРёРµ"""
    description = message.text.strip()

    if description.lower() == 'РїСЂРѕРїСѓСЃС‚РёС‚СЊ':
        description = "Р‘РµР· РѕРїРёСЃР°РЅРёСЏ"

    data = await state.get_data()
    amount = data['amount']
    category = data['category']

    # Р—Р”Р•РЎР¬ Р‘РЈР”Р•Рў РЎРћРҐР РђРќР•РќРР• Р’ Р‘РђР—РЈ Р”РђРќРќР«РҐ
    # TODO: Р”РѕР±Р°РІРёС‚СЊ СЃРѕС…СЂР°РЅРµРЅРёРµ РІ Р‘Р”

    await state.clear()

    await message.answer(
        "вњ… *Р Р°СЃС…РѕРґ СѓСЃРїРµС€РЅРѕ РґРѕР±Р°РІР»РµРЅ!*\n\n"
        f"рџ’і *РЎСѓРјРјР°:* {amount:,.2f} СЂСѓР±.\n"
        f"рџЏ·пёЏ *РљР°С‚РµРіРѕСЂРёСЏ:* {category}\n"
        f"рџ“ќ *РћРїРёСЃР°РЅРёРµ:* {description}\n\n"
        f"рџ’ѕ Р”Р°РЅРЅС‹Рµ СЃРѕС…СЂР°РЅРµРЅС‹ РІ СЃРёСЃС‚РµРјРµ",
        parse_mode="Markdown",
        reply_markup=get_transactions_menu_keyboard()
    )

    logger.info(f"Р”РѕР±Р°РІР»РµРЅ СЂР°СЃС…РѕРґ: {amount} СЂСѓР±, РєР°С‚РµРіРѕСЂРёСЏ: {category}, РѕРїРёСЃР°РЅРёРµ: {description}")


# ========== Р”Р РЈР“РР• РљРќРћРџРљР РўР РђРќР—РђРљР¦РР™ ==========

@router.message(F.text == "рџ“‹ РСЃС‚РѕСЂРёСЏ РѕРїРµСЂР°С†РёР№")
async def show_history(message: Message):
    """РџРѕРєР°Р·Р°С‚СЊ РёСЃС‚РѕСЂРёСЋ РѕРїРµСЂР°С†РёР№"""
    await message.answer(
        "рџ“њ *РСЃС‚РѕСЂРёСЏ С‚СЂР°РЅР·Р°РєС†РёР№*\n\n"
        "рџ”„ Р—Р°РіСЂСѓР·РєР° РґР°РЅРЅС‹С…...\n\n"
        "РЎРєРѕСЂРѕ Р·РґРµСЃСЊ РїРѕСЏРІРёС‚СЃСЏ РёСЃС‚РѕСЂРёСЏ РІР°С€РёС… РѕРїРµСЂР°С†РёР№.\n"
        "РЎРЅР°С‡Р°Р»Р° РґРѕР±Р°РІСЊС‚Рµ РЅРµСЃРєРѕР»СЊРєРѕ РґРѕС…РѕРґРѕРІ Рё СЂР°СЃС…РѕРґРѕРІ!",
        reply_markup=get_transactions_menu_keyboard(),
        parse_mode="Markdown"
    )


@router.message(F.text == "рџ”„ Р РµРіСѓР»СЏСЂРЅС‹Рµ РїР»Р°С‚РµР¶Рё")
async def recurring_payments(message: Message):
    """Р РµРіСѓР»СЏСЂРЅС‹Рµ РїР»Р°С‚РµР¶Рё"""
    await message.answer(
        "рџ”„ *Р РµРіСѓР»СЏСЂРЅС‹Рµ РїР»Р°С‚РµР¶Рё*\n\n"
        "вљ™пёЏ Р­С‚РѕС‚ С„СѓРЅРєС†РёРѕРЅР°Р» РІ СЂР°Р·СЂР°Р±РѕС‚РєРµ.\n"
        "РЎРєРѕСЂРѕ РІС‹ СЃРјРѕР¶РµС‚Рµ РЅР°СЃС‚СЂР°РёРІР°С‚СЊ Р°РІС‚РѕРјР°С‚РёС‡РµСЃРєРёРµ РїР»Р°С‚РµР¶Рё!",
        reply_markup=get_transactions_menu_keyboard(),
        parse_mode="Markdown"
    )


@router.message(F.text == "рџ“‚ РљР°С‚РµРіРѕСЂРёРё")
async def manage_categories(message: Message):
    """РЈРїСЂР°РІР»РµРЅРёРµ РєР°С‚РµРіРѕСЂРёСЏРјРё"""
    await message.answer(
        "рџЏ·пёЏ *РЈРїСЂР°РІР»РµРЅРёРµ РєР°С‚РµРіРѕСЂРёСЏРјРё*\n\n"
        "рџ“Љ *Р”РѕС…РѕРґС‹:*\n"
        f"{get_category_keyboard(INCOME_CATEGORIES)}\n"
        "рџ“Љ *Р Р°СЃС…РѕРґС‹:*\n"
        f"{get_category_keyboard(EXPENSE_CATEGORIES)}\n\n"
        "рџ”§ Р РµРґР°РєС‚РёСЂРѕРІР°РЅРёРµ РєР°С‚РµРіРѕСЂРёР№ СЃРєРѕСЂРѕ Р±СѓРґРµС‚ РґРѕСЃС‚СѓРїРЅРѕ!",
        reply_markup=get_transactions_menu_keyboard(),
        parse_mode="Markdown"
    )


# ========== РћРўРњР•РќРђ Р’Р’РћР”Рђ ==========

@router.message(F.text.lower().in_(["РѕС‚РјРµРЅР°", "cancel", "/cancel"]))
async def cancel_handler(message: Message, state: FSMContext):
    """РћС‚РјРµРЅР° С‚РµРєСѓС‰РµРіРѕ РґРµР№СЃС‚РІРёСЏ"""
    current_state = await state.get_state()

    if current_state is None:
        await message.answer(
            "в„№пёЏ РќРµС‚ Р°РєС‚РёРІРЅС‹С… РґРµР№СЃС‚РІРёР№ РґР»СЏ РѕС‚РјРµРЅС‹.",
            reply_markup=get_transactions_menu_keyboard(),
            parse_mode="Markdown"
        )
        return

    await state.clear()
    await message.answer(
        "вќЊ Р”РµР№СЃС‚РІРёРµ РѕС‚РјРµРЅРµРЅРѕ.\n"
        "Р’РѕР·РІСЂР°С‰Р°РµРјСЃСЏ РІ РјРµРЅСЋ С‚СЂР°РЅР·Р°РєС†РёР№.",
        reply_markup=get_transactions_menu_keyboard(),
        parse_mode="Markdown"
    )

