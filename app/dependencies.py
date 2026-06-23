from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from asyncpg import Connection
from app.database import get_db
import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"

# HTTPBearer — это инструмент который достаёт токен из заголовка запроса
# Фронтенд будет присылать заголовок: Authorization: Bearer <токен>
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Connection = Depends(get_db)
):
    try:
        # Расшифровываем токен и достаём из него данные
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        # Достаём id пользователя из токена
        user_id = int(payload.get("sub"))
    except JWTError:
        # Если токен неверный или просроченный — отказываем в доступе
        raise HTTPException(status_code=401, detail="Невалидный токен")

    # Ищем пользователя в БД по id из токена
    user = await db.fetchrow(
        "SELECT id, email FROM users2 WHERE id = $1", user_id
    )

    if not user:
        raise HTTPException(status_code=401, detail="Пользователь не найден")

    # Возвращаем пользователя — он будет доступен в любом роуте который использует эту функцию
    return dict(user)