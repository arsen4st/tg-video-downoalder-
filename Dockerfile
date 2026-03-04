FROM python:3.11-slim

# Установка ffmpeg (может понадобиться yt-dlp для обработки медиа)
RUN apt-get update && apt-get install -y ffmpeg && rm -rf /var/lib/apt/lists/*

# Создаем рабочую директорию
WORKDIR /app

# Копируем зависимости и устанавливаем их
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем весь код в контейнер
COPY . .

# Создаем папку для загрузок, если её нет
RUN mkdir -p downloads

# Запускаем бота
CMD ["python", "bot.py"]
