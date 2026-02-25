from aiogram import Router, F, types
from aiogram.filters import Command
from keyboards import get_main_kb, get_settings_kb
from database import add_user, set_user_mode
from monitor import get_quakes_report  # Эту функцию вынесем в монитор позже

router = Router()


# 1. Реакция на /start
@router.message(Command("start"))
async def cmd_start(message: types.Message):
    # Асинхронно записываем юзера в БД (Камчатка по умолчанию)
    await add_user(message.chat.id)
    await message.answer(
        "Система мониторинга сейсмики запущена. 🌋\nВыберите действие в меню:",
        reply_markup=get_main_kb()
    )


# 2. Вызов меню настроек
@router.message(F.text == "⚙️ Настройки уведомлений")
async def show_settings(message: types.Message):
    await message.answer("Выберите режим мониторинга:", reply_markup=get_settings_kb())


# 3. Переключение режимов (Камчатка / Мир / Всё)
@router.message(F.text.in_({"🌋 Только Камчатка", "🌍 Весь мир (4.5+)", "🔄 Всё сразу"}))
async def update_mode(message: types.Message):
    mode_map = {
        "🌋 Только Камчатка": "kamchatka",
        "🌍 Весь мир (4.5+)": "world",
        "🔄 Всё сразу": "all"
    }
    new_mode = mode_map[message.text]
    await set_user_mode(message.chat.id, new_mode)
    await message.answer(f"Режим обновлен: {message.text} ✅", reply_markup=get_main_kb())


# 4. Ручной запрос отчета (за 24ч или 7 дней)
@router.message(F.text.contains("последние") | (F.text == "🔄 Обновить данные"))
async def handle_manual_report(message: types.Message):
    days = 7 if "7 дней" in message.text else 1
    wait_msg = await message.answer(f"🔍 Запрашиваю данные USGS за {days} дн...")

    # Получаем готовый текст отчета из модуля мониторинга
    report = await get_quakes_report(days=days)

    await wait_msg.edit_text(report, parse_mode="Markdown", disable_web_page_preview=True)


# Функция для регистрации роутера в bot.py
def register_handlers(dp):
    dp.include_router(router)
