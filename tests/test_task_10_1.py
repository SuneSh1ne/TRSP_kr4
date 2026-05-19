import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

class TestCustomExceptions:
    """Тесты для задания 10.1: Пользовательская обработка ошибок"""
    
    def test_custom_exception_a_negative_number(self):
        """
        Тест CustomExceptionA: отрицательное число
        Должен вернуть 400 Bad Request
        """
        response = client.post("/validate-number/?number=-5")
        assert response.status_code == 400
        data = response.json()
        assert data["error_type"] == "CustomExceptionA"
        assert "положительным" in data["message"].lower()
        assert data["status_code"] == 400
    
    def test_custom_exception_a_odd_number(self):
        """
        Тест CustomExceptionA: нечетное число
        Должен вернуть 400 Bad Request
        """
        response = client.post("/validate-number/?number=3")
        assert response.status_code == 400
        data = response.json()
        assert data["error_type"] == "CustomExceptionA"
        assert "четным" in data["message"].lower()
        assert data["status_code"] == 400
    
    def test_validate_number_success(self):
        """
        Тест успешной валидации числа
        Должен вернуть 200 OK
        """
        response = client.post("/validate-number/?number=4")
        assert response.status_code == 200
        data = response.json()
        assert data["number"] == 4
        assert data["is_valid"] is True
    
    def test_custom_exception_b_resource_not_found(self):
        """
        Тест CustomExceptionB: ресурс не найден
        Должен вернуть 404 Not Found
        """
        response = client.get("/items/999")
        assert response.status_code == 404
        data = response.json()
        assert data["error_type"] == "CustomExceptionB"
        assert "не найден" in data["message"].lower()
        assert data["status_code"] == 404
    
    def test_get_item_success(self):
        """
        Тест успешного получения элемента
        Должен вернуть 200 OK
        """
        response = client.get("/items/50")
        assert response.status_code == 200
        data = response.json()
        assert data["item_id"] == 50
        assert data["name"] == "Item 50"
    
    def test_error_response_structure(self):
        """
        Проверка структуры ответа об ошибке
        """
        response = client.post("/validate-number/?number=1")
        assert response.status_code == 400
        data = response.json()
        
        # Проверка наличия всех полей ErrorResponse
        assert "status_code" in data
        assert "message" in data
        assert "error_type" in data
        assert "details" in data