import sys
import os

root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

import pytest
import allure
from api.api_client import APIClient
from utils.methods import generate_random_string

@pytest.fixture
def new_courier():
    api_client = APIClient()

    login = f"test_courier_{generate_random_string(8)}"
    password = "test_pass_123"
    first_name = "TestName"

    payload = {
        "login": login,
        "password": password,
        "firstName": first_name
    }
    response = api_client.create_courier(payload)

    yield login, password, first_name

    with allure.step(f"Очистка: удаление курьера '{login}'"):
        # Получаем ID курьера для удаления
        courier_id = api_client.get_courier_id(login, password)

        if courier_id:
            delete_response = api_client.delete_courier(courier_id)
            if delete_response.status_code not in [200, 201]:
                pytest.fail(
                    f"Не удалось удалить курьера '{login}'. "
                    f"Статус: {delete_response.status_code}, Тело: {delete_response.text}"
                )
        else:
            pytest.fail(f"Не удалось получить ID курьера '{login}' для удаления")

@pytest.fixture
def created_order():
    api_client = APIClient()

    # Создаём заказ
    payload = {
        "street": "ул. Ленина",
        "from": 1,
        "to": 10,
        "comment": "Тест заказа",
        "color": ["BLACK"]
    }
    response = api_client.create_order(payload)

    if response.status_code != 201:
        pytest.fail(f"Не удалось создать тестовый заказ. Статус: {response.status_code}, Тело: {response.text}")

    data = response.json()
    track = data.get("track")

    yield track  # Отдаём track тесту

    with allure.step(f"Очистка: отмена заказа с track={track}"):
        cancel_response = api_client.cancel_order(track)
        if cancel_response.status_code not in [200, 201]:
            pytest.fail(
                f"Не удалось отменить заказ {track}. Статус: {cancel_response.status_code}, "
                f"Тело: {cancel_response.text}"
            )