from pydantic import BaseModel
from typing import Any, Optional

class ErrorResponse(BaseModel):
    """
    Стандартная модель ответа об ошибке
    Используется в задании 10.1 и 10.2
    """
    status_code: int
    message: str
    error_type: str
    details: Optional[Any] = None

    class Config:
        json_schema_extra = {
            "example": {
                "status_code": 400,
                "message": "Описание ошибки",
                "error_type": "CustomExceptionA",
                "details": None
            }
        }