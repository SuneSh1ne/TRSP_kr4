from pydantic import BaseModel, EmailStr, constr, conint
from typing import Optional

class UserCreate(BaseModel):
    """
    Модель Pydantic для создания пользователя
    Задание 10.2: Проверка данных запроса
    
    Поля:
    - username: строка, обязательное
    - age: целое число > 18, обязательное
    - email: валидный email, обязательное
    - password: строка от 8 до 16 символов, обязательное
    - phone: строка, опциональное, по умолчанию 'Unknown'
    """
    username: str
    age: conint(gt=18)  # greater than 18
    email: EmailStr
    password: constr(min_length=8, max_length=16)
    phone: Optional[str] = 'Unknown'

    class Config:
        json_schema_extra = {
            "example": {
                "username": "john_doe",
                "age": 25,
                "email": "john@example.com",
                "password": "securepass123",
                "phone": "+1234567890"
            }
        }