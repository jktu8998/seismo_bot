from aiogram.utils.keyboard import ReplyKeyboardBuilder
from aiogram.types import ReplyKeyboardMarkup

from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardMarkup

def get_settings_kb() -> ReplyKeyboardMarkup:
    """Меню выбора режима мониторинга"""
    builder = ReplyKeyboardBuilder()

    builder.button(text="🌋 Только Камчатка")
    builder.button(text="🌍 Весь мир (4.5+)")
    builder.button(text="🔄 Всё сразу")
    builder.button(text="🏠 Назад")

    # Выстраиваем в столбик для удобства на телефоне
    builder.adjust(1, 1, 1, 1)

    return builder.as_markup(resize_keyboard=True)




def get_main_kb() -> ReplyKeyboardMarkup:
    """Главное меню бота"""
    builder = ReplyKeyboardBuilder()

    # Добавляем кнопки. Каждая кнопка — это отдельный вызов .button()
    builder.button(text="🔄 Обновить данные")
    builder.button(text="📊 Последние 24 часа")
    builder.button(text="📅 Выбрать период")
    builder.button(text="⚙️ Настройки уведомлений")

    # .adjust(1, 2, 1) распределяет кнопки по рядам:
    # 1-й ряд: Обновить (на всю ширину)
    # 2-й ряд: 24 часа и 7 дней (две в ряд)
    # 3-й ряд: Настройки (на всю ширину)
    builder.adjust(1, 2, 1)

    # resize_keyboard=True делает кнопки компактными (не на пол-экрана)
    return builder.as_markup(resize_keyboard=True)



def get_days_inline_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    # Создаем кнопки от 1 до 7
    for day in range(1, 8):
        builder.button(text=str(day), callback_data=f"days_{day}")

    # Выстраиваем их в один или два ряда
    builder.adjust(4, 3)
    return builder.as_markup()

