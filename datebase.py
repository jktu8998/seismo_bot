import aiosqlite
import logging

DB_PATH = 'seismo_bot.db'

async def init_db():
    """Создает таблицу при запуске, если её нет"""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                chat_id INTEGER PRIMARY KEY,
                mode TEXT DEFAULT 'kamchatka'
            )
        ''')
        await db.commit()
    logging.info("🗄 База данных инициализирована.")

async def add_user(chat_id: int):
    """Регистрирует нового юзера (или игнорирует, если уже есть)"""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            'INSERT OR IGNORE INTO users (chat_id) VALUES (?)',
            (chat_id,)
        )
        await db.commit()

async def set_user_mode(chat_id: int, mode: str):
    """Обновляет режим уведомлений (kamchatka, world, all)"""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            'UPDATE users SET mode = ? WHERE chat_id = ?',
            (mode, chat_id)
        )
        await db.commit()

async def get_users_by_mode(needed_mode: str):
    """Возвращает список chat_id тех, кому нужно отправить уведомление"""
    async with aiosqlite.connect(DB_PATH) as db:
        # Логика: если событие 'kamchatka', шлем тем, у кого 'kamchatka' или 'all'
        # Если 'world', шлем тем, у кого 'world' или 'all'
        query = "SELECT chat_id FROM users WHERE mode = ? OR mode = 'all'"
        async with db.execute(query, (needed_mode,)) as cursor:
            rows = await cursor.fetchall()
            return [row[0] for row in rows]

async def get_users_mode(chat_id: int):
    """Возвращает текущий режим пользователя"""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute('SELECT mode FROM users WHERE chat_id = ?', (chat_id,)) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else 'kamchatka' # По умолчанию Камчатка
