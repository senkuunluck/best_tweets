FROM python:3.11

# Рабочая директория
WORKDIR /code

# Копируем зависимости
COPY server/requirements.txt ./requirements.txt
RUN pip install --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt

# Копируем весь серверный код
COPY server /code/server

# Устанавливаем PYTHONPATH, чтобы Python видел пакет best_tweets
ENV PYTHONPATH=/code

# Запуск uvicorn
CMD ["uvicorn", "server.app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload", "--log-level", "debug"]