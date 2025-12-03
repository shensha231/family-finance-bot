import os
from dotenv import load_dotenv

# Загружаем настройки из .env файла
load_dotenv()


class Config:
    # Токен бота из .env файла
    BOT_TOKEN = os.getenv('BOT_TOKEN')

    # Настройки базы данных из .env файла
    DB_HOST = os.getenv('DB_HOST')
    DB_NAME = os.getenv('DB_NAME')
    DB_USER = os.getenv('DB_USER')
    DB_PASSWORD = os.getenv('DB_PASSWORD')
    DB_PORT = os.getenv('DB_PORT', 5432)
