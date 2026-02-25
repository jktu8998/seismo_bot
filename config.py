import os
from dotenv import load_dotenv

# Загружаем данные из файла .env в систему
load_dotenv()

# Вытаскиваем токен.
# Если его нет в .env, программа выдаст ошибку сразу, а не упадет потом.
TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    exit("Ошибка: BOT_TOKEN не найден в файле .env")
