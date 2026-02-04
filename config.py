import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise ValueError("❌ BOT_TOKEN не найден в .env файле!")

print(f"✅ Токен загружен: {BOT_TOKEN[:10]}...")

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///family_finance.db")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")