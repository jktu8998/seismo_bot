# Берем готовый образ с установленным Python (slim — легкая версия)
FROM python:3.12-slim

# Указываем папку внутри контейнера, где будет лежать код
WORKDIR /home/o/Desktop/earthquake_bot

# Копируем список библиотек и устанавливаем их
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем все остальные файлы бота
COPY . .

# Запускаем скрипт
CMD ["python", "bot.py"]
