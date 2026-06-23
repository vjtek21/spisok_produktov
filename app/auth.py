from fastapi import APIRouter, Depends, HTTPException
from asyncpg import Connection
from pydantic import BaseModel
import bcrypt
from jose import jwt
from datetime import datetime, timedelta
from app.database import get_db
import os
from dotenv import load_dotenv
from app.dependencies import get_current_user

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")  # секретный ключ из .env, им подписываем токены
ALGORITHM = "HS256"  # алгоритм шифрования токена

router = APIRouter(prefix="/auth")  # все роуты в этом файле будут начинаться с /auth



# Схема — описывает что мы ожидаем получить от пользователя в запросе
# FastAPI автоматически проверит что email и password есть в запросе
class UserCreate(BaseModel):
    email: str
    password: str


# Превращаем пароль в хэш перед сохранением в БД
# Например "mypassword123" -> "$2b$12$KIX..."
def hash_password(password: str) -> str:
    # кодируем строку в байты, bcrypt работает только с байтами
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def verify_password(plain: str, hashed: str) -> bool:
    # сравниваем введённый пароль с хэшем из БД
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))


# Создаём JWT токен после успешного логина
# Токен содержит id пользователя и срок жизни
def create_token(user_id: int) -> str:
    payload = {
        "sub": str(user_id),  # кладём id юзера в токен
        "exp": datetime.utcnow() + timedelta(hours=24)  # токен живёт 24 часа
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

@router.post("/register")
async def register(data: UserCreate, db: Connection = Depends(get_db)):
    # Проверяем что пользователь с таким email ещё не существует
    existing = await db.fetchrow(
        "SELECT id FROM users2 WHERE email = $1", data.email
    )
    if existing:
        raise HTTPException(status_code=400, detail="Email уже занят")

    # Хэшируем пароль — никогда не храним пароль в открытом виде
    hashed = hash_password(data.password)

    # Сохраняем пользователя в БД
    # RETURNING означает — верни мне данные только что созданной записи
    user = await db.fetchrow(
        "INSERT INTO users2 (email, hashed_password) VALUES ($1, $2) RETURNING id, email",
        data.email, hashed
    )

    return {"id": user["id"], "email": user["email"]}

@router.post("/login")
async def login(data: UserCreate, db: Connection = Depends(get_db)):
    # Ищем пользователя в БД по email
    # fetchrow возвращает одну строку или None если не нашёл
    user = await db.fetchrow(
        "SELECT * FROM users2 WHERE email = $1", data.email
    )

    # Если пользователь не найден — говорим что email или пароль неверный
    # Специально не уточняем что именно неверно — это безопаснее
    if not user:
        raise HTTPException(status_code=401, detail="Неверный email или пароль")

    # Проверяем пароль — сравниваем введённый пароль с хэшем из БД
    # verify_password сама знает как сравнить, нам не нужно думать об этом
    if not verify_password(data.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Неверный email или пароль")

    # Если всё хорошо — создаём токен с id пользователя
    # Этот токен пользователь будет присылать с каждым запросом
    token = create_token(user["id"])

    # Возвращаем токен пользователю
    # Он сохранит его на фронтенде и будет использовать дальше
    return {"access_token": token}

@router.get("/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    return current_user