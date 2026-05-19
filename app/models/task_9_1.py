from sqlalchemy import Column, Integer, String, Float
from app.database import Base

class Product(Base):
    """
    Модель SQLAlchemy для таблицы products
    Задание 9.1: Миграции базы данных
    """
    __tablename__ = "products"

    # Первичный ключ с автоинкрементом
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Название продукта (обязательное, строка)
    title = Column(String, nullable=False)
    
    # Цена продукта (обязательное, число с плавающей точкой)
    price = Column(Float, nullable=False)
    
    # Количество на складе (обязательное, целое число)
    count = Column(Integer, nullable=False)
    
    # Добавлено в миграции 2 (задание 9.1, шаг 6)
    description = Column(String, nullable=False, server_default='')

    def __repr__(self):
        return f"<Product(id={self.id}, title='{self.title}', price={self.price})>"