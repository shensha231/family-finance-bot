# handlers/family/manage.py
import secrets
import sqlite3
from datetime import datetime
from telegram import Update
from telegram.ext import ContextTypes
from database.models import get_user_family

# ========== ЗАКОММЕНТИРОВАТЬ ЭТУ ФУНКЦИЮ (строки 8-45) ==========
# async def create_family(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Создание семьи"""
#     user = update.effective_user
#     user_id = user.id
#
#     if get_user_family(user_id):
#         await update.message.reply_text("❌ Вы уже состоите в семье!")
#         return
#
#     if context.args:
#         family_name = " ".join(context.args)
#         family_code = secrets.token_hex(4).upper()
#
#         conn = sqlite3.connect('family_finance.db')
#         cur = conn.cursor()
#
#         cur.execute(
#             "INSERT INTO families (family_name, family_code, created_by, created_date) VALUES (?, ?, ?, ?)",
#             (family_name, family_code, user_id, datetime.now().isoformat())
#         )
#         family_id = cur.lastrowid
#
#         cur.execute(
#             "INSERT INTO family_members (user_id, user_name, family_id, join_date) VALUES (?, ?, ?, ?)",
#             (user_id, user.full_name, family_id, datetime.now().isoformat())
#         )
#
#         conn.commit()
#         conn.close()
#
#         await update.message.reply_text(
#             f"🎉 **Семья создана!**\n\n"
#             f"🏠 Название: {family_name}\n"
#             f"🔑 Код приглашения: `{family_code}`\n\n"
#             "📣 **Что дальше?**\n"
#             "• Передайте код другим членам семьи\n"
#             "• Начните добавлять доходы и расходы\n"
#             "• Используйте кнопки для управления бюджетом\n"
#             "• Используйте /formulas для математических расчетов",
#             parse_mode='Markdown'
#         )
#     else:
#         await update.message.reply_text(
#             "❌ Укажите название семьи!\n\n"
#             "📝 **Пример:**\n"
#             "`/create_family Семья Ивановых`\n"
#             "`/create_family Наша дружная семья`",
#             parse_mode='Markdown'
#         )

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

            await update.message.reply_text(
                f"🎉 **Вы в семье!**\n\n"
                f"🏠 Вы присоединились к семье: {family_name}\n\n"
                "📣 **Что дальше?**\n"
                "• Добавляйте доходы и расходы\n"
                "• Смотрите общую статистику\n"
                "• Получайте финансовые советы\n"
                "• Используйте /formulas для расчетов"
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
    info_text += f"🏠 **Название: {family_name}**\n"
    info_text += f"🔑 Код приглашения: `{family_code}`\n"
    info_text += f"📊 Всего операций: {transaction_count}\n\n"

    info_text += f"👨‍👩‍👧‍👦 **Участники ({len(members)}):**\n"
    for i, (user_name, join_date) in enumerate(members, 1):
        join_date_str = datetime.fromisoformat(join_date).strftime("%d.%m.%Y")
        info_text += f"{i}. {user_name} (с {join_date_str})\n"

    info_text += f"\n💡 **Чтобы пригласить новых участников:**\n"
    info_text += f"Отправьте им код: `{family_code}`\n"
    info_text += f"Или команду: `/join {family_code}`"

    await update.message.reply_text(info_text, parse_mode='Markdown')