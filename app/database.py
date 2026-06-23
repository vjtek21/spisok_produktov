import asyncpg
import os
from dotenv import load_dotenv

load_dotenv()  # загружает переменные из .env

DATABASE_URL = os.getenv("DATABASE_URL")  # читаем значение по имени переменной

pool = None

async def get_pool():
    global pool
    if pool is None:
        pool = await asyncpg.create_pool(DATABASE_URL)
    return pool

async def get_db():
    p = await get_pool()
    async with p.acquire() as connection:
        yield connection