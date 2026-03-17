FROM python:3.12-slim

WORKDIR /app

# Установка системных зависимостей
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libffi-dev \
    && rm -rf /var/lib/apt/lists/*

# Копируем файлы проекта
COPY pyproject.toml README.md ./
COPY appraiser_photo_bot_max/ appraiser_photo_bot_max/
COPY handlers/ handlers/
COPY max_bot.py .
COPY buttons.py .
COPY states.py .
COPY config.py .

# Создаем необходимые директории
RUN mkdir -p /app/temp /app/logs /app/documents && \
    chmod 755 /app/temp /app/logs /app/documents

# Устанавливаем пакет в режиме разработки
RUN pip install --no-cache-dir -e . && \
    pip install --no-cache-dir maxapi

# Создаем пользователя
RUN useradd -m -u 1000 botuser && chown -R botuser:botuser /app
USER botuser

# Создаем volume для персистентных данных
VOLUME ["/app/logs", "/app/documents", "/app/temp"]

# Запускаем бота
ENTRYPOINT ["python", "max_cli.py"]