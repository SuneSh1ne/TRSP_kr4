import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

class TestValidation:
    """Тесты для задания 10.2: Проверка данных запроса и валидация"""
    
    def test_valid_user_creation(self):
        """
        Тест создания пользователя с валидными данными
        Должен вернуть 200 OK
        """
        user_data = {
            "username": "john_doe",
            "age": 25,
            "email": "john@example.com",
            "password": "securepass123",
            "phone": "+1234567890"
        }
        response = client.post("/users/", json=user_data)
        assert response.status_code == 200
        data = response.json()
        assert data["user_data"]["username"] == "john_doe"
    
    def test_invalid_age_under_18(self):
        """
        Тест с возрастом меньше 18
        Должен вернуть 422 Unprocessable Entity
        """
        user_data = {
            "username": "young_user",
            "age": 15,
            "email": "young@example.com",
            "password": "securepass123"
        }
        response = client.post("/users/", json=user_data)
        assert response.status_code == 422
        data = response.json()
        # Проверяем структуру ErrorResponse
        assert "error_type" in data
        assert data["error_type"] == "ValidationError"
        # Проверяем, что в деталях есть информация о поле age
        assert data["details"] is not None
        assert any("age" in str(error.get("loc", [])).lower() for error in data["details"])
    
    def test_invalid_email(self):
        """
        Тест с невалидным email
        Должен вернуть 422 Unprocessable Entity
        """
        user_data = {
            "username": "bad_email_user",
            "age": 25,
            "email": "not-an-email",
            "password": "securepass123"
        }
        response = client.post("/users/", json=user_data)
        assert response.status_code == 422
        data = response.json()
        # Проверяем структуру ErrorResponse
        assert data["error_type"] == "ValidationError"
        # Проверяем, что в деталях есть информация о поле email
        assert data["details"] is not None
        assert any("email" in str(error.get("loc", [])).lower() for error in data["details"])
    
    def test_short_password(self):
        """
        Тест с слишком коротким паролем
        Должен вернуть 422 Unprocessable Entity
        """
        user_data = {
            "username": "weak_user",
            "age": 30,
            "email": "weak@example.com",
            "password": "123"  # Слишком короткий (< 8)
        }
        response = client.post("/users/", json=user_data)
        assert response.status_code == 422
        data = response.json()
        # Проверяем структуру ErrorResponse
        assert data["error_type"] == "ValidationError"
        # Проверяем, что в деталях есть информация о поле password
        assert data["details"] is not None
        assert any("password" in str(error.get("loc", [])).lower() for error in data["details"])
    
    def test_long_password(self):
        """
        Тест с слишком длинным паролем
        Должен вернуть 422 Unprocessable Entity
        """
        user_data = {
            "username": "long_pass_user",
            "age": 35,
            "email": "long@example.com",
            "password": "a" * 20  # Слишком длинный (> 16)
        }
        response = client.post("/users/", json=user_data)
        assert response.status_code == 422
        data = response.json()
        # Проверяем структуру ErrorResponse
        assert data["error_type"] == "ValidationError"
        # Проверяем, что в деталях есть информация о поле password
        assert data["details"] is not None
        assert any("password" in str(error.get("loc", [])).lower() for error in data["details"])
    
    def test_missing_required_fields(self):
        """
        Тест без обязательных полей
        Должен вернуть 422 Unprocessable Entity
        """
        user_data = {
            "username": "incomplete"
        }
        response = client.post("/users/", json=user_data)
        assert response.status_code == 422
        data = response.json()
        assert data["error_type"] == "ValidationError"
    
    def test_default_phone_value(self):
        """
        Тест значения по умолчанию для телефона
        """
        user_data = {
            "username": "no_phone_user",
            "age": 28,
            "email": "no_phone@example.com",
            "password": "validpass123"
        }
        response = client.post("/users/", json=user_data)
        assert response.status_code == 200
        data = response.json()
        assert data["user_data"]["phone"] == "Unknown"
    
    def test_multiple_validation_errors(self):
        """
        Тест с несколькими ошибками валидации одновременно
        Должен вернуть 422 с информацией о всех ошибках
        """
        user_data = {
            "username": "",
            "age": 15,
            "email": "not-an-email",
            "password": "123"
        }
        response = client.post("/users/", json=user_data)
        assert response.status_code == 422
        data = response.json()
        assert data["error_type"] == "ValidationError"
        assert data["details"] is not None
        # Должно быть несколько ошибок
        assert len(data["details"]) >= 2
    
    def test_boundary_values(self):
        """
        Тест граничных значений
        """
        # Возраст ровно 19 (должен пройти)
        user_data = {
            "username": "boundary_user",
            "age": 19,
            "email": "boundary@example.com",
            "password": "12345678"  # Ровно 8 символов
        }
        response = client.post("/users/", json=user_data)
        assert response.status_code == 200
        
        # Возраст ровно 18 (должен не пройти)
        user_data["age"] = 18
        response = client.post("/users/", json=user_data)
        assert response.status_code == 422
        
        # Пароль ровно 16 символов (должен пройти)
        user_data = {
            "username": "boundary_user2",
            "age": 20,
            "email": "boundary2@example.com",
            "password": "a" * 16
        }
        response = client.post("/users/", json=user_data)
        assert response.status_code == 200