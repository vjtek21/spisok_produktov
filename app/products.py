from fastapi import APIRouter, Depends, HTTPException
from asyncpg import Connection
from pydantic import BaseModel
from app.database import get_db
from app.dependencies import get_current_user

router = APIRouter(prefix="/products")


class ProductCreate(BaseModel):
    name: str
    quantity: str = "1"


@router.get("/")
async def get_products(
    db: Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    products = await db.fetch(
        "SELECT * FROM products2 WHERE user_id = $1", current_user["id"]
    )
    return [dict(p) for p in products]


@router.post("/")
async def add_product(
    data: ProductCreate,
    db: Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    product = await db.fetchrow(
        "INSERT INTO products2 (name, quantity, user_id) VALUES ($1, $2, $3) RETURNING *",
        data.name, data.quantity, current_user["id"]
    )
    return dict(product)


@router.delete("/{product_id}")
async def delete_product(
    product_id: int,
    db: Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    product = await db.fetchrow(
        "SELECT * FROM products2 WHERE id = $1 AND user_id = $2",
        product_id, current_user["id"]
    )

    if not product:
        raise HTTPException(status_code=404, detail="Продукт не найден")

    await db.execute(
        "DELETE FROM products2 WHERE id = $1", product_id
    )
    return {"detail": "Продукт удалён"}

class ProductUpdate(BaseModel):
    is_checked: bool  # фронтенд присылает true/false когда ставит галочку


@router.patch("/{product_id}")
async def update_product(
    product_id: int,
    data: ProductUpdate,
    db: Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    # Проверяем что продукт существует и принадлежит текущему пользователю
    product = await db.fetchrow(
        "SELECT * FROM products2 WHERE id = $1 AND user_id = $2",
        product_id, current_user["id"]
    )

    if not product:
        raise HTTPException(status_code=404, detail="Продукт не найден")

    # Обновляем галочку
    updated = await db.fetchrow(
        "UPDATE products2 SET is_checked = $1 WHERE id = $2 RETURNING *",
        data.is_checked, product_id
    )

    return dict(updated)