from aiogram import Router, F, types
from aiogram.filters import Command
from keyboards import get_main_kb, get_settings_kb
from datebase import add_user, set_user_mode
from monitor import get_quakes_report  # Эту функцию вынесем в монитор позже
from logbot import user_logger # Импортируем наш логгер

router = Router()


# 1. Реакция на /start
@router.message(Command("start"))
async def cmd_start(message: types.Message):
    # Асинхронно записываем юзера в БД (Камчатка по умолчанию)
    # Логируем: ID пользователя и его имя/username
    user_logger.info(f"{message.from_user.id} | {message.from_user.full_name} | STARTED BOT")
    await add_user(message.chat.id)
    await message.answer(
        "Система мониторинга сейсмики запущена. 🌋\nВыберите действие в меню:",
        reply_markup=get_main_kb()
    )


# 2. Вызов меню настроек
@router.message(F.text == "⚙️ Настройки уведомлений")
async def show_settings(message: types.Message):
    user_logger.info(f"{message.from_user.id} | {message.from_user.full_name} | OPENED SETTINGS")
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


# В handlers.py заменяем старый кусок на этот:

@router.message(F.text.in_({"🔄 Обновить данные", "📊 Последние 24 часа"}))
async def handle_manual_report(message: types.Message):
    wait_msg = await message.answer("🔍 Синхронизация... Проверяю ваши настройки.")

    # Передаем ID того, кто нажал кнопку
    report_text = await get_quakes_report(days=1.0, user_id=message.from_user.id)

    await wait_msg.edit_text(report_text, parse_mode="Markdown", disable_web_page_preview=True)


# Функция для регистрации роутера в bot.py
def register_handlers(dp):
    dp.include_router(router)


from keyboards import get_days_inline_kb


# 1. Юзер нажал "Выбрать период" в обычном меню
@router.message(F.text == "📅 Выбрать период")
async def show_days_choice(message: types.Message):
    await message.answer("За сколько дней показать отчет?", reply_markup=get_days_inline_kb())


# 2. Ловим нажатие цифры (Callback)
@router.callback_query(F.data.startswith("days_"))
async def process_days_choice(callback: types.CallbackQuery):
    # Вытаскиваем число из callback_data (например, из "days_3" берем 3)
    days = int(callback.data.split("_")[1])

    # Уведомляем телеграм, что кнопка нажата (чтобы она не "тикала")
    await callback.answer(f"Загружаю данные за {days} дн.")

    # Редактируем сообщение, вызывая наш отчет
    report_text = await get_quakes_report(days=float(days), user_id=callback.from_user.id)

    # ВАЖНО: редактируем текст сообщения, в котором были кнопки
    await callback.message.edit_text(report_text, parse_mode="Markdown", disable_web_page_preview=True)
