
import logging

# Общая настройка (оставляем для ошибок системы)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("system.log"),
        logging.StreamHandler()
    ]
)

# Создаем отдельный логгер для юзеров
user_logger = logging.getLogger("user_activity")
user_handler = logging.FileHandler("users.log", encoding="utf-8")
user_formatter = logging.Formatter("%(asctime)s | ID: %(message)s")
user_handler.setFormatter(user_formatter)
user_logger.addHandler(user_handler)
user_logger.propagate = False # Чтобы логи юзеров не дублировались в системный лог

