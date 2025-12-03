import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()


def test_connection():
    print("🔍 Проверяем подключение к базе данных...")

    try:
        conn = psycopg2.connect(
            host=os.getenv('DB_HOST'),
            database=os.getenv('DB_NAME'),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD'),
            port=os.getenv('DB_PORT')
        )

        print("✅ УСПЕХ! Подключение к базе данных работает!")
        conn.close()
        print("🔒 Соединение закрыто")

    except Exception as e:
        print(f"❌ ОШИБКА: {e}")


if __name__ == "__main__":
    test_connection()