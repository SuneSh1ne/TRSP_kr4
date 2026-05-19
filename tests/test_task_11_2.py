import pytest
from httpx import AsyncClient, ASGITransport
from faker import Faker
from app.main import app, reset_storage

# Инициализация Faker для генерации тестовых данных
fake = Faker()

# Фикстура для очистки хранилища
@pytest.fixture(autouse=True)
def clean_storage():
    """Очищает хранилище перед каждым тестом"""
    reset_storage()
    yield

# Фикстура для Faker
@pytest.fixture
def faker():
    """Возвращает экземпляр Faker"""
    return fake

class TestAsyncCRUD:
    """
    Асинхронные тесты для задания 11.2
    Используют pytest-asyncio, httpx.AsyncClient и Faker
    """
    
    @pytest.mark.asyncio
    async def test_create_user_async(self, faker):
        """
        Асинхронный тест создания пользователя
        Использует Faker для генерации данных
        """
        user_data = {
            "username": faker.user_name(),
            "age": faker.random_int(min=18, max=100)
        }
        
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post("/api/users/", json=user_data)
            
            assert response.status_code == 201
            data = response.json()
            assert data["username"] == user_data["username"]
            assert data["age"] == user_data["age"]
            assert "id" in data
            assert data["id"] == 1
    
    @pytest.mark.asyncio
    async def test_get_existing_user_async(self, faker):
        """
        Асинхронный тест получения пользователя
        """
        user_data = {
            "username": faker.user_name(),
            "age": faker.random_int(min=18, max=100)
        }
        
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # Создаем пользователя
            create_response = await client.post("/api/users/", json=user_data)
            user_id = create_response.json()["id"]
            
            # Получаем пользователя
            get_response = await client.get(f"/api/users/{user_id}")
            
            assert get_response.status_code == 200
            data = get_response.json()
            assert data["username"] == user_data["username"]
            assert data["age"] == user_data["age"]
            assert data["id"] == user_id
    
    @pytest.mark.asyncio
    async def test_get_nonexistent_user_async(self):
        """
        Асинхронный тест получения несуществующего пользователя
        Ожидаемый статус: 404 Not Found
        """
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/api/users/99999")
            
            assert response.status_code == 404
            data = response.json()
            # Исправлено: проверяем detail
            assert "detail" in data
            assert "не найден" in str(data["detail"]).lower()
    
    @pytest.mark.asyncio
    async def test_delete_existing_user_async(self, faker):
        """
        Асинхронный тест удаления пользователя
        Ожидаемый статус: 204 No Content
        """
        user_data = {
            "username": faker.user_name(),
            "age": faker.random_int(min=18, max=100)
        }
        
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # Создаем пользователя
            create_response = await client.post("/api/users/", json=user_data)
            user_id = create_response.json()["id"]
            
            # Удаляем пользователя
            delete_response = await client.delete(f"/api/users/{user_id}")
            assert delete_response.status_code == 204
            
            # Проверяем, что пользователь удален
            get_response = await client.get(f"/api/users/{user_id}")
            assert get_response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_delete_nonexistent_user_async(self):
        """
        Асинхронный тест повторного удаления пользователя
        Ожидаемый статус: 404 Not Found
        """
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # Пытаемся удалить несуществующего
            response = await client.delete("/api/users/99999")
            assert response.status_code == 404
            data = response.json()
            # Исправлено: проверяем detail
            assert "detail" in data
            assert "не найден" in str(data["detail"]).lower()
    
    @pytest.mark.asyncio
    async def test_multiple_users_async(self, faker):
        """
        Асинхронный тест создания нескольких пользователей
        """
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            for i in range(5):
                user_data = {
                    "username": faker.user_name(),
                    "age": faker.random_int(min=18, max=80)
                }
                response = await client.post("/api/users/", json=user_data)
                assert response.status_code == 201
                assert response.json()["id"] == i + 1
    
    @pytest.mark.asyncio
    async def test_edge_cases_async(self, faker):
        """
        Асинхронный тест граничных случаев
        """
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # Тест с минимальным возрастом
            user_data = {
                "username": faker.user_name(),
                "age": 0
            }
            response = await client.post("/api/users/", json=user_data)
            assert response.status_code == 201
            
            # Тест с очень большим возрастом
            user_data = {
                "username": faker.user_name(),
                "age": 150
            }
            response = await client.post("/api/users/", json=user_data)
            assert response.status_code == 201
            
            # Тест с длинным именем
            user_data = {
                "username": faker.text(max_nb_chars=100),
                "age": 30
            }
            response = await client.post("/api/users/", json=user_data)
            assert response.status_code == 201
    
    @pytest.mark.asyncio
    async def test_isolation_between_tests_async(self, faker):
        """
        Тест изоляции состояния между тестами
        """
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # Создаем пользователя
            user_data = {
                "username": faker.user_name(),
                "age": faker.random_int(min=18, max=100)
            }
            response = await client.post("/api/users/", json=user_data)
            assert response.status_code == 201
            assert response.json()["id"] == 1
            
            # Удаляем пользователя
            await client.delete("/api/users/1")
            
            # Проверяем, что хранилище пустое
            response = await client.get("/api/users/1")
            assert response.status_code == 404