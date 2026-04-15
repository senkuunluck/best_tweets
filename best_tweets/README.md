# Итоговый проект python-advanced "Best Tweets API"
## Описание проекта
[![Python](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115.0-brightgreen.svg)](https://fastapi.tiangolo.com/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0%2B-orange.svg)](https://www.sqlalchemy.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**Современный Twitter-подобный API** на **FastAPI** с асинхронным **SQLAlchemy** и PostgreSQL/SQLite.
Полная поддержка твитов, лайков, подписок, медиафайлов и автоматической документации OpenAPI.

## ✨ Особенности
- 🐳 **FastAPI** с автоматической OpenAPI/Swagger документацией
- ⚡ **Асинхронный SQLAlchemy** с поддержкой PostgreSQL и SQLite
- 💾 **ORM модели** с отношениями (Many-to-Many для лайков/подписок)
- 🔐 **API Key аутентификация** через HTTP Headers
- 📱 **RESTful endpoints** для твитов, пользователей, лайков, подписок
- 🧪 **Pytest** с полным покрытием + async fixtures
- 🐳 **Docker-ready** с PostgreSQL и Redis (опционально)

## 📱 API Endpoints

| Метод | Endpoint | Описание |
|-------|----------|----------|
| `POST` | `/api/tweets` | Создать твит |
| `GET` | `/api/tweets` | Получить все твиты |
| `DELETE` | `/api/tweets/{id}` | Удалить твит |
| `POST` | `/api/tweets/{id}/likes` | Лайкнуть твит |
| `DELETE` | `/api/tweets/{id}/likes` | Убрать лайк |
| `GET` | `/api/users/me` | Получить текущего пользователя |
| `GET` | `/api/users/{id}` | Получить пользователя по ID |
| `POST` | `/api/users/{id}/follow` | Подписаться |
| `DELETE` | `/api/users/{id}/follow` | Отписаться |

## Использование
Чтобы установить данный проект, необходимо выполнить следующие команды:

### 1. Клонируйте репозиторий
```bash
git clone <https://gitlab.skillbox.ru/aleksandr_marchenko_6/python_advanced_diploma>
cd best_tweets
```

### 2. Создайте виртуальное окружение
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

### 3. Запустите сервер
```bash
docker-compose up --build
```

### 4. Откройте документацию
- **Swagger UI**: http://localhost:8000/docs

## 🧪 Запуск тестов


### Перед запуском тестов установите зависимости
```bash
pip install -r r.txt
```

```bash
# Из корня проекта (best_tweets/)
# Windows PowerShell
$env:PYTHONPATH="."; pytest server/app/tests -v

# Linux/Mac
PYTHONPATH=. pytest server/app/tests -v
```

## To do
- [x] Добавить крутое README
- [ ] Всё переписать

## Команда проекта
- Александр Марченко - Backend разработчик

