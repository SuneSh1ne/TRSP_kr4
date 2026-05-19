from pydantic import BaseModel
from typing import Optional

class UserIn(BaseModel):
    """
    Модель для создания пользователя (задания 11.1 и 11.2)
    """
    username: str
    age: int

    class Config:
        json_schema_extra = {
            "example": {
                "username": "john_doe",
                "age": 25
            }
        }

class UserOut(BaseModel):
    """
    Модель для ответа с данными пользователя (задания 11.1 и 11.2)
    """
    id: int
    username: str
    age: int

    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "username": "john_doe",
                "age": 25
            }
        }