# 🛒 Grocery List — FastAPI + PostgreSQL

Список продуктов с авторизацией пользователей.

## Стек
- **FastAPI** — backend + API
- **PostgreSQL** — база данных
- **SQLAlchemy (async)** — ORM
- **Alembic** — миграции
- **JWT (jose)** — авторизация
- **bcrypt** — хэш паролей

## Структура проекта

```
grocery_list/
├── app/
│   ├── main.py          # FastAPI app, CORS, роутеры
│   ├── config.py        # Настройки из .env
│   ├── database.py      # Async SQLAlchemy engine + session
│   ├── models.py        # User, Product модели
│   ├── schemas.py       # Pydantic схемы (request/response)
│   ├── dependencies.py  # get_current_user (JWT decode)
│   └── routers/
│       ├── auth.py      # POST /auth/register, /auth/login
│       └── products.py  # GET/POST/PATCH/DELETE /products
├── alembic/             # Миграции БД
├── static/
│   └── index.html       # Фронтенд (SPA)
├── .env.example
├── alembic.ini
└── requirements.txt
```

## Запуск

### 1. PostgreSQL
```bash
# Создать базу данных
createdb grocery_db

# Или через psql:
psql -U postgres -c "CREATE DATABASE grocery_db;"
```

### 2. Настройка окружения
```bash
cp .env.example .env
# Отредактировать .env — вставить свой DATABASE_URL и SECRET_KEY
```

### 3. Установка зависимостей
```bash
python -m venv venv
source venv/bin/activate      # Linux/macOS
# venv\Scripts\activate       # Windows

pip install -r requirements.txt
```

### 4. Миграции
```bash
# Создать первую миграцию
alembic revision --autogenerate -m "initial"

# Применить к базе
alembic upgrade head
```

### 5. Запуск сервера
```bash
uvicorn app.main:app --reload
```

Открыть в браузере: **http://localhost:8000**

API документация: **http://localhost:8000/docs**

## API эндпоинты

| Метод | URL | Описание | Auth |
|-------|-----|----------|------|
| POST | /auth/register | Регистрация | — |
| POST | /auth/login | Получить JWT токен | — |
| GET | /auth/me | Текущий пользователь | ✓ |
| GET | /products/ | Список продуктов | ✓ |
| POST | /products/ | Добавить продукт | ✓ |
| PATCH | /products/{id} | Обновить (имя/кол-во/отметка) | ✓ |
| DELETE | /products/{id} | Удалить продукт | ✓ |

## Авторизация

После логина клиент получает JWT токен и отправляет его в заголовке:
```
Authorization: Bearer <token>
```

Каждый пользователь видит только свои продукты.
