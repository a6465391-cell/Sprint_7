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
def api_client():
    return APIClient()

@pytest.fixture
def new_courier(api_client):

    login = f"test_courier_{generate_random_string(8)}"
    password = "test_pass_123"
    first_name = "TestName"

    payload = {"login": login, "password": password, "firstName": first_name}
    api_client.create_courier(payload)

    yield login, password, first_name

    with allure.step(f"Очистка: удаление курьера '{login}'"):
        courier_id = api_client.get_courier_id(login, password)
        if courier_id:
            delete_response = api_client.delete_courier(courier_id)
            if delete_response.status_code not in [200, 201]:
                allure.attach(
                    f"login={login}, статус {delete_response.status_code}, "
                    f"тело: {delete_response.text}",
                    name="Не удалось удалить курьера",
                    attachment_type=allure.attachment_type.TEXT,)
        else:
            allure.attach(
                f"Не удалось получить ID курьера '{login}' для удаления",
                name="Ошибка очистки",
                attachment_type=allure.attachment_type.TEXT,)

@pytest.fixture
def created_couriers(api_client):
    created = []
    yield created

    for login, password in created:
        with allure.step(f"Очистка: удаление курьера '{login}'"):
            courier_id = api_client.get_courier_id(login, password)
            if courier_id:
                api_client.delete_courier(courier_id)

@pytest.fixture
def created_order(api_client):

    order = {}
    yield order
    track = order.get("track")
    if track:
        with allure.step(f"Очистка: отмена заказа с track={track}"):
            cancel_response = api_client.cancel_order(track)
            if cancel_response.status_code not in [200, 201]:
                allure.attach(
                    f"track={track}, статус {cancel_response.status_code}, "
                    f"тело: {cancel_response.text}",
                    name="Не удалось отменить заказ",
                    attachment_type=allure.attachment_type.TEXT,)
