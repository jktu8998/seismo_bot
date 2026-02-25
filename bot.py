import asyncio
import logging
from aiogram import Bot, Dispatcher
from config import TOKEN  # Токен выносим в отдельный конфиг/env
from datebase import init_db
from handlers import register_handlers
from monitor import check_updates_loop  # Вынесем логику опроса API сюда


async def main():
    # 1. Инициализация логов (уровень INFO, чтобы не спамить в консоль)
    logging.basicConfig(level=logging.INFO)

    # 2. Подготовка БД (создание таблиц, если их нет)
    await init_db()

    # 3. Инициализация бота и диспетчера
    bot = Bot(token=TOKEN)
    dp = Dispatcher()

    # 4. Регистрация всех хендлеров (команд и кнопок)
    register_handlers(dp)

    # 5. Запуск фоновой задачи мониторинга USGS в «бесконечном» таске
    asyncio.create_task(check_updates_loop(bot))

    # 6. Очистка очереди (чтобы бот не отвечал на старые сообщения после простоя)
    await bot.delete_webhook(drop_pending_updates=True)

    # 7. Старт прослушки сообщений (Polling)
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
