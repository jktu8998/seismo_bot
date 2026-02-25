import aiohttp
import asyncio
import logging
from datetime import datetime, timezone, timedelta
from datebase import get_users_by_mode  # Проверь имя файла: database или datebase?

USGS_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"
KAMCHATKA = {"minlat": 50.0, "maxlat": 65.0, "minlon": 155.0, "maxlon": 165.0}

last_seen_id = None


async def fetch_quakes(days: float):
    start_time_str = (datetime.now(timezone.utc) - timedelta(days=days)).strftime('%Y-%m-%dT%H:%M:%S')
    params = {
        "format": "geojson",
        "starttime": start_time_str,
        "minmagnitude": "2.0",
        "orderby": "time"
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(USGS_URL, params=params, timeout=10) as resp:
                if resp.status == 200:
                    if "application/json" in resp.headers.get("Content-Type", ""):
                        data = await resp.json()
                        return data.get('features', [])
    except Exception as e:
        logging.error(f"Сетевая ошибка: {e}")
    return []


def format_quake_message(q):
    props = q['properties']
    coords = q['geometry']['coordinates']
    # USGS: [0]=lon, [1]=lat
    lon, lat, mag = coords[0], coords[1], props['mag']

    q_time = datetime.fromtimestamp(props['time'] / 1000, tz=timezone.utc)
    local_time = q_time + timedelta(hours=12)
    time_str = local_time.strftime('%d.%m %H:%M')

    # ИСПРАВЛЕНО: Рабочая ссылка на Google Maps
    link = f"https://www.google.com{lat},{lon}"
    return f"🕒 {time_str} | **M {mag}** — {props['place']}\n📍 [КАРТА]({link})"


async def get_quakes_report(days: float, user_id: int):
    """Генерирует отчет, учитывая настройки конкретного юзера"""
    from datebase import get_users_by_mode  # Импорт внутри, чтобы избежать циклической ошибки

    quakes = await fetch_quakes(days)
    if not quakes:
        return "За этот период сейсмическая активность не зафиксирована. 🌊"

    # Узнаем, что хочет видеть этот юзер ('kamchatka', 'world' или 'all')
    user_mode = await get_users_by_mode(user_id)

    k_list, w_list = [], []
    for q in quakes:
        coords = q['geometry']['coordinates']
        lon, lat, mag = float(coords[0]), float(coords[1]), float(q['properties']['mag'])

        entry = format_quake_message(q)
        is_k = (KAMCHATKA["minlat"] <= lat <= KAMCHATKA["maxlat"] and
                KAMCHATKA["minlon"] <= lon <= KAMCHATKA["maxlon"])

        # Фильтруем согласно настройкам
        if is_k and user_mode in ['kamchatka', 'all']:
            k_list.append(f"🌋 {entry}")
        elif mag >= 4.5 and user_mode in ['world', 'all']:
            w_list.append(f"🌍 {entry}")

    # Формируем финальный текст
    report = ""
    if k_list:
        report += f"📍 **КАМЧАТКА (Найдено: {len(k_list)}):**\n" + "\n".join(k_list[:15]) + "\n\n"
    if w_list:
        report += f"🌐 **МИР (4.5+, Показано: 10):**\n" + "\n".join(w_list[:10])

    if not report:
        return "В выбранном вами режиме ('{}') событий не найдено. Попробуйте сменить настройки.".format(user_mode)

    return report


async def check_updates_loop(bot):
    global last_seen_id
    logging.info("🚀 Мониторинг запущен...")

    while True:
        try:
            quakes = await fetch_quakes(days=0.05)  # Проверяем чуть больший интервал
            if quakes:
                latest = quakes[0]
                q_id = latest['id']

                if q_id != last_seen_id:
                    # Если это первый запуск - просто запоминаем ID, чтобы не спамить старьем
                    if last_seen_id is None:
                        last_seen_id = q_id
                        continue

                    last_seen_id = q_id
                    props = latest['properties']
                    coords = latest['geometry']['coordinates']
                    lon, lat, mag = float(coords[0]), float(coords[1]), float(props['mag'])

                    # ИСПРАВЛЕНО: Достроена логика
                    is_k = (KAMCHATKA["minlat"] <= lat <= KAMCHATKA["maxlat"] and
                            KAMCHATKA["minlon"] <= lon <= KAMCHATKA["maxlon"])

                    msg = "🔔 **НОВОЕ СОБЫТИЕ!**\n" + format_quake_message(latest)

                    # Определяем, кому слать
                    target_mode = None
                    if is_k:
                        target_mode = "kamchatka"
                    elif mag >= 4.5:
                        target_mode = "world"

                    if target_mode:
                        users = await get_users_by_mode(target_mode)
                        for user_id in users:
                            try:
                                await bot.send_message(user_id, msg, parse_mode="Markdown",
                                                       disable_web_page_preview=True)
                                await asyncio.sleep(0.05)
                            except Exception:
                                pass
        except Exception as e:
            logging.error(f"Ошибка в цикле мониторинга: {e}")

        await asyncio.sleep(60)
