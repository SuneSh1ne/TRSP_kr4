import pytest
from fastapi.testclient import TestClient
from app.main import app, reset_storage

client = TestClient(app)

# Фикстура для очистки хранилища перед каждым тестом
@pytest.fixture(autouse=True)
def clean_storage():
    """Очищает хранилище перед каждым тестом"""
    reset_storage()
    yield

class TestCRUDOperations:
    """Тесты для задания 11.1: Модульное тестирование CRUD операций"""
    
    def test_create_user_success(self):
        """
        Тест успешного создания пользователя
        Ожидаемый статус: 201 Created
        """
        user_data = {"username": "testuser", "age": 25}
        response = client.post("/api/users/", json=user_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["username"] == "testuser"
        assert data["age"] == 25
        assert "id" in data
        assert data["id"] == 1
    
    def test_create_multiple_users(self):
        """
        Тест создания нескольких пользователей с разными ID
        """
        users = [
            {"username": "user1", "age": 20},
            {"username": "user2", "age": 25},
            {"username": "user3", "age": 30}
        ]
        
        for i, user_data in enumerate(users):
            response = client.post("/api/users/", json=user_data)
            assert response.status_code == 201
            assert response.json()["id"] == i + 1
    
    def test_get_existing_user(self):
        """
        Тест получения существующего пользователя
        Ожидаемый статус: 200 OK
        """
        # Создаем пользователя
        create_response = client.post(
            "/api/users/",
            json={"username": "getuser", "age": 35}
        )
        user_id = create_response.json()["id"]
        
        # Получаем его
        get_response = client.get(f"/api/users/{user_id}")
        assert get_response.status_code == 200
        assert get_response.json()["username"] == "getuser"
        assert get_response.json()["age"] == 35
    
    def test_get_nonexistent_user(self):
        """
        Тест получения несуществующего пользователя
        Ожидаемый статус: 404 Not Found
        """
        response = client.get("/api/users/999")
        assert response.status_code == 404
        data = response.json()
        # Проверяем, что есть поле detail (исправлено)
        assert "detail" in data
        assert "не найден" in str(data["detail"]).lower()
    
    def test_delete_existing_user(self):
        """
        Тест удаления существующего пользователя
        Ожидаемый статус: 204 No Content
        """
        # Создаем пользователя
        create_response = client.post(
            "/api/users/",
            json={"username": "delete_user", "age": 40}
        )
        user_id = create_response.json()["id"]
        
        # Удаляем его
        delete_response = client.delete(f"/api/users/{user_id}")
        assert delete_response.status_code == 204
        
        # Проверяем, что пользователь удален
        get_response = client.get(f"/api/users/{user_id}")
        assert get_response.status_code == 404
    
    def test_delete_nonexistent_user(self):
        """
        Тест удаления несуществующего пользователя
        Ожидаемый статус: 404 Not Found
        """
        response = client.delete("/api/users/999")
        assert response.status_code == 404
        data = response.json()
        # Проверяем, что есть поле detail (исправлено)
        assert "detail" in data
        assert "не найден" in str(data["detail"]).lower()
    
    def test_create_user_edge_cases(self):
        """
        Тест граничных случаев при создании пользователя
        """
        # Минимальный возраст
        response = client.post(
            "/api/users/",
            json={"username": "min_age", "age": 0}
        )
        assert response.status_code == 201
        
        # Очень длинное имя пользователя
        response = client.post(
            "/api/users/",
            json={"username": "a" * 100, "age": 50}
        )
        assert response.status_code == 201