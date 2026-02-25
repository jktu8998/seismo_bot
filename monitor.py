import aiohttp
import asyncio
import logging
from datetime import datetime, timezone, timedelta
from datebase import get_users_by_mode

USGS_URL = "https://earthquake.usgs.gov"
KAMCHATKA = {"minlat": 50.0, "maxlat": 65.0, "minlon": 155.0, "maxlon": 165.0}

# Храним ID последнего события в памяти, чтобы не спамить
last_seen_id = None


async def fetch_quakes(days: float):
    """Низкоуровневый запрос к API USGS"""
    starttime = (datetime.now(timezone.utc) - timedelta(days=days)).strftime('%Y-%m-%dT%H:%M:%S')
    params = {"format": "geojson", "starttime": starttime, "minmagnitude": "2.0", "orderby": "time"}

    try:
        # На слабом железе лучше открывать сессию на каждый вызов,
        # чтобы не держать лишнее соединение в фоне
        async with aiohttp.ClientSession() as session:
            async with session.get(USGS_URL, params=params, timeout=10) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return data.get('features', [])
    except Exception as e:
        logging.error(f"Ошибка API: {e}")
    return []


def format_quake_message(q):
    """Превращает JSON-объект события в красивую строку для Telegram"""
    props = q['properties']
    coords = q['geometry']['coordinates']
    lon, lat, mag = coords[0], coords[1], props['mag']

    # Время: UTC -> Камчатка (UTC+12)
    q_time = datetime.fromtimestamp(props['time'] / 1000, tz=timezone.utc)
    local_time = q_time + timedelta(hours=12)
    time_str = local_time.strftime('%d.%m %H:%M')

    link = f"https://www.google.com{lat},{lon}"
    return f"🕒 {time_str} | **M {mag}** — {props['place']}\n📍 [КАРТА]({link})"


async def get_quakes_report(days: float):
    """Для ручного запроса: собирает отчет текстом"""
    quakes = await fetch_quakes(days)
    if not quakes: return "За этот период всё спокойно. 👌"

    k_list, w_list = [], []
    for q in quakes:
        coords = q['geometry']['coordinates']
        lon, lat, mag = coords[0], coords[1], q['properties']['mag']

        entry = format_quake_message(q)

        # Фильтр: Камчатка или мощный мир
        if (KAMCHATKA["minlat"] <= lat <= KAMCHATKA["maxlat"] and
                KAMCHATKA["minlon"] <= lon <= KAMCHATKA["maxlon"]):
            k_list.append(f"🌋 {entry}")
        elif mag >= 4.5:
            w_list.append(f"🌍 {entry}")

    report = ""
    if k_list: report += "📍 **КАМЧАТКА:**\n" + "\n".join(k_list[:10]) + "\n\n"
    if w_list: report += "🌐 **МИР (4.5+):**\n" + "\n".join(w_list[:10])
    return report or "Ничего существенного не найдено."


async def check_updates_loop(bot):
    """Фоновая задача: проверяет новые толчки раз в минуту"""
    global last_seen_id
    logging.info("Мониторинг запущен...")

    while True:
        # Проверяем события за последние 15 минут
        quakes = await fetch_quakes(days=0.01)
        if quakes:
            latest = quakes[0]
            q_id = latest['id']

            if q_id != last_seen_id:
                last_seen_id = q_id
                # Логика уведомления аналогична отчету, но только для ОДНОГО события
                mag = latest['properties']['mag']
                coords = latest['geometry']['coordinates']
                lon, lat = coords[0], coords[1]

                is_k = (KAMCHATKA["minlat"] <= lat <= KAMCHATKA["maxlat"] and ...)

                msg = "🔔 **НОВОЕ СОБЫТИЕ!**\n" + format_quake_message(latest)

                # Рассылка
                mode = "kamchatka" if is_k else "world" if mag >= 4.5 else None
                if mode:
                    users = await get_users_by_mode(mode)
                    for user_id in users:
                        try:
                            await bot.send_message(user_id, msg, parse_mode="Markdown", disable_web_page_preview=True)
                            await asyncio.sleep(0.05)  # Пауза для процессора
                        except:
                            pass

        await asyncio.sleep(60)  # Спим минуту
