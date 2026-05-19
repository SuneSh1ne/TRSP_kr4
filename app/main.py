from fastapi import FastAPI, Request, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.orm import Session
from itertools import count
from threading import Lock
from typing import Dict

# Импорт моделей
from app.models.task_9_1 import Product
from app.models.task_10_1 import ErrorResponse
from app.models.task_10_2 import UserCreate
from app.models.task_11 import UserIn, UserOut

# Импорт исключений
from app.exceptions import CustomExceptionA, CustomExceptionB

# Импорт базы данных
from app.database import get_db, engine, Base

# Создание таблиц (для задания 9.1)
Base.metadata.create_all(bind=engine)

# Инициализация FastAPI приложения
app = FastAPI(
    title="Контрольная работа №4",
    description="Технологии разработки серверных приложений",
    version="1.0.0"
)

# ============================================================
# Внутреннее хранилище для заданий 11.1 и 11.2
# ============================================================
db_storage: Dict[int, dict] = {}
_id_seq = count(start=1)
_id_lock = Lock()

def next_user_id() -> int:
    """Генерация следующего ID пользователя (потокобезопасно)"""
    with _id_lock:
        return next(_id_seq)

def reset_storage():
    """Сброс хранилища (для тестов)"""
    global db_storage, _id_seq, _id_lock
    db_storage.clear()
    _id_seq = count(start=1)
    _id_lock = Lock()

# ============================================================
# Обработчики исключений (Задание 10.1)
# ============================================================

@app.exception_handler(CustomExceptionA)
async def custom_exception_a_handler(request: Request, exc: CustomExceptionA):
    """
    Обработчик для CustomExceptionA
    Возвращает статус 400 Bad Request
    """
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status_code=exc.status_code,
            message=exc.detail,
            error_type="CustomExceptionA",
            details={"custom_code": "BUSINESS_RULE_VIOLATION"}
        ).model_dump()
    )

@app.exception_handler(CustomExceptionB)
async def custom_exception_b_handler(request: Request, exc: CustomExceptionB):
    """
    Обработчик для CustomExceptionB
    Возвращает статус 404 Not Found
    """
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status_code=exc.status_code,
            message=exc.detail,
            error_type="CustomExceptionB",
            details={"custom_code": "RESOURCE_NOT_FOUND"}
        ).model_dump()
    )

# Обработчик ошибок валидации (Задание 10.2)
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """
    Обработчик для HTTP исключений
    Возвращает стандартный ответ с detail
    """
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Обработчик для ошибок валидации Pydantic
    Возвращает детальную информацию об ошибках
    """
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=ErrorResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            message="Ошибка валидации данных",
            error_type="ValidationError",
            details=exc.errors()
        ).model_dump()
    )

# ============================================================
# Эндпоинты для задания 9.1 (Продукты с БД)
# ============================================================

@app.get("/products/", tags=["Задание 9.1"])
def get_products(db: Session = Depends(get_db)):
    """
    Получение списка всех продуктов
    GET /products/
    Статус: 200 OK - успешный запрос
    """
    products = db.query(Product).all()
    return products

@app.post("/products/", tags=["Задание 9.1"], status_code=status.HTTP_201_CREATED)
def create_product(title: str, price: float, count: int, description: str = "", 
                   db: Session = Depends(get_db)):
    """
    Создание нового продукта
    POST /products/
    Статус: 201 Created - продукт успешно создан
    Статус: 400 Bad Request - невалидные данные
    """
    product = Product(
        title=title,
        price=price,
        count=count,
        description=description
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product

@app.get("/products/{product_id}", tags=["Задание 9.1"])
def get_product(product_id: int, db: Session = Depends(get_db)):
    """
    Получение продукта по ID
    GET /products/{product_id}
    Статус: 200 OK - продукт найден
    Статус: 404 Not Found - продукт не найден
    """
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Продукт с ID {product_id} не найден"
        )
    return product

@app.put("/products/{product_id}", tags=["Задание 9.1"])
def update_product(product_id: int, title: str = None, price: float = None, 
                   count: int = None, description: str = None,
                   db: Session = Depends(get_db)):
    """
    Обновление продукта
    PUT /products/{product_id}
    Статус: 200 OK - продукт обновлен
    Статус: 404 Not Found - продукт не найден
    """
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Продукт с ID {product_id} не найден"
        )
    
    if title is not None:
        product.title = title
    if price is not None:
        product.price = price
    if count is not None:
        product.count = count
    if description is not None:
        product.description = description
    
    db.commit()
    db.refresh(product)
    return product

@app.delete("/products/{product_id}", tags=["Задание 9.1"], status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    """
    Удаление продукта
    DELETE /products/{product_id}
    Статус: 204 No Content - продукт удален
    Статус: 404 Not Found - продукт не найден
    """
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Продукт с ID {product_id} не найден"
        )
    db.delete(product)
    db.commit()
    return None

# ============================================================
# Эндпоинты для задания 10.1 (Пользовательские исключения)
# ============================================================

@app.get("/items/{item_id}", tags=["Задание 10.1"])
def get_item(item_id: int):
    """
    Получение элемента по ID с демонстрацией CustomExceptionB
    GET /items/{item_id}
    Статус: 200 OK - элемент найден
    Статус: 404 Not Found - элемент не найден (CustomExceptionB)
    """
    # Имитация проверки: элемент с ID > 100 существует
    if item_id > 100:
        raise CustomExceptionB(f"Элемент с ID {item_id} не найден в системе")
    return {"item_id": item_id, "name": f"Item {item_id}"}

@app.post("/validate-number/", tags=["Задание 10.1"])
def validate_number(number: int):
    """
    Валидация числа с демонстрацией CustomExceptionA
    POST /validate-number/
    Статус: 200 OK - число валидно
    Статус: 400 Bad Request - число не соответствует требованиям (CustomExceptionA)
    """
    # Бизнес-правило: число должно быть четным и больше 0
    if number <= 0:
        raise CustomExceptionA("Число должно быть положительным")
    if number % 2 != 0:
        raise CustomExceptionA("Число должно быть четным")
    return {"number": number, "is_valid": True}

# ============================================================
# Эндпоинты для задания 10.2 (Валидация данных)
# ============================================================

@app.post("/users/", tags=["Задание 10.2"], response_model=dict)
def create_user_validated(user: UserCreate):
    """
    Создание пользователя с валидацией
    POST /users/
    Статус: 201 Created - пользователь создан
    Статус: 422 Unprocessable Entity - ошибка валидации
    Статус: 400 Bad Request - другие ошибки запроса
    """
    # Здесь может быть бизнес-логика создания пользователя
    return {
        "message": "Пользователь успешно создан",
        "user_data": user.model_dump()
    }

# ============================================================
# Эндпоинты для заданий 11.1 и 11.2 (CRUD пользователей)
# ============================================================

@app.post("/api/users/", tags=["Задание 11"], response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user_endpoint(user: UserIn):
    """
    Создание пользователя
    POST /api/users/
    Статус: 201 Created - пользователь создан
    """
    user_id = next_user_id()
    db_storage[user_id] = user.model_dump()
    return {"id": user_id, **db_storage[user_id]}

@app.get("/api/users/{user_id}", tags=["Задание 11"], response_model=UserOut)
def get_user_endpoint(user_id: int):
    """
    Получение пользователя по ID
    GET /api/users/{user_id}
    Статус: 200 OK - пользователь найден
    Статус: 404 Not Found - пользователь не найден
    """
    if user_id not in db_storage:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    return {"id": user_id, **db_storage[user_id]}

@app.delete("/api/users/{user_id}", tags=["Задание 11"], status_code=status.HTTP_204_NO_CONTENT)
def delete_user_endpoint(user_id: int):
    """
    Удаление пользователя
    DELETE /api/users/{user_id}
    Статус: 204 No Content - пользователь удален
    Статус: 404 Not Found - пользователь не найден
    """
    if user_id not in db_storage:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    del db_storage[user_id]
    return None

# ============================================================
# Корневой эндпоинт
# ============================================================
@app.get("/")
def root():
    """Корневой эндпоинт"""
    return {
        "message": "API Контрольной работы №4",
        "docs": "/docs",
        "redoc": "/redoc"
    }