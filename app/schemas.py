from datetime import datetime

from pydantic import BaseModel, EmailStr


# ----- Auth -----

class UserCreate(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    created_at: datetime

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: int | None = None


# ----- Products -----

class ProductCreate(BaseModel):
    name: str
    quantity: str = "1"


class ProductUpdate(BaseModel):
    name: str | None = None
    quantity: str | None = None
    is_checked: bool | None = None


class ProductResponse(BaseModel):
    id: int
    name: str
    quantity: str
    is_checked: bool
    created_at: datetime
    user_id: int

    model_config = {"from_attributes": True}
