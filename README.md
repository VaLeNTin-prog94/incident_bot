# Incident Bot

Телеграм-бот для регистрации инцидентов + FastAPI-бэкенд с SQLite.  
Бот умеет создавать инциденты, показывать список (с фильтрами/пагинацией) и обновлять статус.

## 🧱 Стек
- Python 3.11
- Aiogram 3.7+ (FSM, Inline/Reply клавиатуры)
- FastAPI + Uvicorn
- SQLAlchemy + SQLite (aiosqlite)
- Docker / Docker Compose

## 📁 Структура проекта
```text
incident_bot/
├─ app/                      # API (FastAPI)
│  ├─ routes/                # роуты, схемы, CRUD, БД
│  │  ├─ incidents.py
│  │  ├─ crud.py
│  │  ├─ database.py
│  │  ├─ models.py
│  │  ├─ schemas.py
│  │  ├─ config.py
│  │  └─ logger.py
│  └─ main.py                # точка входа API
├─ bot/                      # Телеграм-бот (Aiogram 3)
│  ├─ api_client.py
│  ├─ handlers.py
│  └─ main.py                # точка входа бота
├─ Dockerfile
├─ docker-compose.yml
├─ requirements.txt
└─ .env                      # переменные окружения (см. ниже)
```


## ⚙️ Переменные окружения (.env)
Создайте файл `.env` в корне (рядом с `docker-compose.yml`):

```env
# Telegram
BOT_TOKEN=123456:ABCDEF_your_bot_token

# Бот обращается к API по docker-сетке по имени сервиса "api"
API_URL=http://api:8000

# Путь к базе внутри контейнера API (файл будет смонтирован наружу)

DB_URL=sqlite+aiosqlite:///./data/incidents.db
```
🚀 Быстрый старт (Docker Compose, локально)

Требования: установлен Docker и Docker Compose.

# Из корня проекта
```
docker compose up -d --build
```
Логи:

```
docker compose logs -f api
docker compose logs -f bot
```

### Проверка:

Swagger API: ``` http://localhost:8000/docs```

В Telegram напишите боту: /start.