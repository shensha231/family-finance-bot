from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder


def get_main_keyboard() -> ReplyKeyboardMarkup:
    """Р“Р»Р°РІРЅР°СЏ РєР»Р°РІРёР°С‚СѓСЂР°"""
    builder = ReplyKeyboardBuilder()

    buttons = [
        KeyboardButton(text="рџ’° РўСЂР°РЅР·Р°РєС†РёРё"),
        KeyboardButton(text="рџ‘ЁвЂЌрџ‘©вЂЌрџ‘§вЂЌрџ‘¦ РЎРµРјСЊСЏ"),
        KeyboardButton(text="рџЋЇ Р¦РµР»Рё"),
        KeyboardButton(text="рџ“Љ РђРЅР°Р»РёС‚РёРєР°"),
        KeyboardButton(text="рџ¤– AI РЎРѕРІРµС‚С‹"),
        KeyboardButton(text="вљ™пёЏ РќР°СЃС‚СЂРѕР№РєРё")
    ]

    for button in buttons:
        builder.add(button)

    builder.adjust(2, 2, 2)
    return builder.as_markup(resize_keyboard=True)


def get_transactions_keyboard() -> ReplyKeyboardMarkup:
    """РљР»Р°РІРёР°С‚СѓСЂР° РґР»СЏ С‚СЂР°РЅР·Р°РєС†РёР№"""
    builder = ReplyKeyboardBuilder()

    buttons = [
        KeyboardButton(text="рџ’µ Р”РѕР±Р°РІРёС‚СЊ РґРѕС…РѕРґ"),
        KeyboardButton(text="рџ’ё Р”РѕР±Р°РІРёС‚СЊ СЂР°СЃС…РѕРґ"),
        KeyboardButton(text="рџ“‹ РСЃС‚РѕСЂРёСЏ РѕРїРµСЂР°С†РёР№"),
        KeyboardButton(text="рџ“‚ РљР°С‚РµРіРѕСЂРёРё"),
        KeyboardButton(text="рџ”„ Р РµРіСѓР»СЏСЂРЅС‹Рµ РїР»Р°С‚РµР¶Рё"),
        KeyboardButton(text="рџ”™ РќР°Р·Р°Рґ")
    ]

    for button in buttons:
        builder.add(button)

    builder.adjust(2, 2, 2)
    return builder.as_markup(resize_keyboard=True)


def get_family_keyboard() -> ReplyKeyboardMarkup:
    """РљР»Р°РІРёР°С‚СѓСЂР° РґР»СЏ СЃРµРјСЊРё"""
    builder = ReplyKeyboardBuilder()

    buttons = [
        KeyboardButton(text="рџ‘Ґ РЈС‡Р°СЃС‚РЅРёРєРё"),
        KeyboardButton(text="рџ“Љ РћР±С‰РёР№ Р±СЋРґР¶РµС‚"),
        KeyboardButton(text="рџ‘‘ РџСЂР°РІР° РґРѕСЃС‚СѓРїР°"),
        KeyboardButton(text="рџЏ  РЎРѕР·РґР°С‚СЊ СЃРµРјСЊСЋ"),
        KeyboardButton(text="рџ”— РџСЂРёСЃРѕРµРґРёРЅРёС‚СЊСЃСЏ"),
        KeyboardButton(text="рџ”™ РќР°Р·Р°Рґ")
    ]

    for button in buttons:
        builder.add(button)

    builder.adjust(2, 2, 2)
    return builder.as_markup(resize_keyboard=True)


def get_goals_keyboard() -> ReplyKeyboardMarkup:
    """РљР»Р°РІРёР°С‚СѓСЂР° РґР»СЏ С†РµР»РµР№"""
    builder = ReplyKeyboardBuilder()

    buttons = [
        KeyboardButton(text="рџЋЇ РќРѕРІСѓСЋ С†РµР»СЊ"),
        KeyboardButton(text="рџ“€ РњРѕРё С†РµР»Рё"),
        KeyboardButton(text="рџ’° Р’РЅРµСЃС‚Рё СЃСЂРµРґСЃС‚РІР°"),
        KeyboardButton(text="рџЏ† Р”РѕСЃС‚РёР¶РµРЅРёСЏ"),
        KeyboardButton(text="рџ”™ РќР°Р·Р°Рґ")
    ]

    for button in buttons:
        builder.add(button)

    builder.adjust(2, 2, 1)
    return builder.as_markup(resize_keyboard=True)


def get_analysis_keyboard() -> ReplyKeyboardMarkup:
    """РљР»Р°РІРёР°С‚СѓСЂР° РґР»СЏ Р°РЅР°Р»РёС‚РёРєРё"""
    builder = ReplyKeyboardBuilder()

    buttons = [
        KeyboardButton(text="рџ“… РћС‚С‡РµС‚ Р·Р° РјРµСЃСЏС†"),
        KeyboardButton(text="рџ“Љ РЎС‚Р°С‚РёСЃС‚РёРєР°"),
        KeyboardButton(text="рџ“€ Р“СЂР°С„РёРєРё"),
        KeyboardButton(text="рџ”® РџСЂРѕРіРЅРѕР·"),
        KeyboardButton(text="рџ“Ѓ Р­РєСЃРїРѕСЂС‚"),
        KeyboardButton(text="рџ”™ РќР°Р·Р°Рґ")
    ]

    for button in buttons:
        builder.add(button)

    builder.adjust(2, 2, 2)
    return builder.as_markup(resize_keyboard=True)


def get_ai_keyboard() -> ReplyKeyboardMarkup:
    """РљР»Р°РІРёР°С‚СѓСЂР° РґР»СЏ AI"""
    builder = ReplyKeyboardBuilder()

    buttons = [
        KeyboardButton(text="рџ’Ў РџРѕР»СѓС‡РёС‚СЊ СЃРѕРІРµС‚"),
        KeyboardButton(text="рџ“Љ РџСЂРѕР°РЅР°Р»РёР·РёСЂРѕРІР°С‚СЊ"),
        KeyboardButton(text="рџЋЇ РџРѕРјРѕС‰СЊ СЃ С†РµР»СЏРјРё"),
        KeyboardButton(text="рџ’° РћРїС‚РёРјРёР·РёСЂРѕРІР°С‚СЊ"),
        KeyboardButton(text="рџ“ќ Р—Р°РґР°С‚СЊ РІРѕРїСЂРѕСЃ"),
        KeyboardButton(text="рџ”™ РќР°Р·Р°Рґ")
    ]

    for button in buttons:
        builder.add(button)

    builder.adjust(2, 2, 2)
    return builder.as_markup(resize_keyboard=True)


def get_settings_keyboard() -> ReplyKeyboardMarkup:
    """РљР»Р°РІРёР°С‚СѓСЂР° РЅР°СЃС‚СЂРѕРµРє"""
    builder = ReplyKeyboardBuilder()

    buttons = [
        KeyboardButton(text="рџЊЌ Р’Р°Р»СЋС‚Р°"),
        KeyboardButton(text="рџ”” РЈРІРµРґРѕРјР»РµРЅРёСЏ"),
        KeyboardButton(text="рџЋЁ РўРµРјР°"),
        KeyboardButton(text="рџ“Љ Р›РёРјРёС‚С‹"),
        KeyboardButton(text="рџ—‘пёЏ РћС‡РёСЃС‚РёС‚СЊ РґР°РЅРЅС‹Рµ"),
        KeyboardButton(text="рџ”™ РќР°Р·Р°Рґ")
    ]

    for button in buttons:
        builder.add(button)

    builder.adjust(2, 2, 2)
    return builder.as_markup(resize_keyboard=True)
