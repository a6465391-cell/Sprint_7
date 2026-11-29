import pytest
import allure
from api.api_client import APIClient
from utils.methods import generate_random_string

@allure.epic("API Яндекс Самокат")
@allure.feature("Курьеры")
class TestCourier:

    def setup_method(self):
        self.api_client = APIClient()

    def make_payload(self, login=None, **overrides):
        payload = {
            "login": login or f"test_courier_{generate_random_string(8)}",
            "password": "test_pass_123",
            "firstName": "TestName",}
        payload.update(overrides)
        return payload

    @allure.story("Создание курьера")
    @allure.title("Успешное создание курьера")
    def test_courier_creation_success(self):
        payload = self.make_payload()

        try:
            with allure.step("Создание курьера"):
                response = self.api_client.create_courier(payload)

            with allure.step("Проверка статуса ответа"):
                assert response.status_code == 201, (
                    f"Ожидался 201, получен {response.status_code}. Тело: {response.text}")

            with allure.step("Проверка тела ответа"):
                data = response.json()
                assert data == {"ok": True}, f"Ожидался {{'ok': True}}, получен {data}"
        finally:
            with allure.step("Очистка: удаление курьера"):
                courier_id = self.api_client.get_courier_id(
                    payload["login"], payload["password"])
                if courier_id:
                    self.api_client.delete_courier(courier_id)

    @allure.story("Создание курьера с неполными данными")
    @allure.title("Ошибка 400 при отсутствии обязательного поля '{missing_field}'")
    @pytest.mark.parametrize("missing_field", ["login", "password"])
    def test_courier_creation_missing_required_field(self, missing_field):
        payload = self.make_payload()
        del payload[missing_field]

        with allure.step(f"Попытка создания курьера без поля '{missing_field}'"):
            response = self.api_client.create_courier(payload)

        with allure.step("Проверка статуса ответа"):
            assert response.status_code == 400, (
                f"Ожидался 400, получен {response.status_code}. Тело: {response.text}")

        with allure.step("Проверка тела ошибки"):
            data = response.json()
            assert "message" in data, f"В теле ответа нет сообщения об ошибке: {data}"
            assert isinstance(data["message"], str), "Поле message должно быть строкой"

    @allure.story("Создание курьера")
    @allure.title("Создание курьера без first_name (поле необязательно)")
    def test_courier_creation_without_first_name(self):
        payload = self.make_payload()
        del payload["firstName"]

        try:
            with allure.step("Создание курьера без поля first_name"):
                response = self.api_client.create_courier(payload)

            with allure.step("Проверка статуса ответа"):
                assert response.status_code == 201, (
                    f"Ожидался 201, получен {response.status_code}. Тело: {response.text}")

            with allure.step("Проверка тела ответа"):
                data = response.json()
                assert data == {"ok": True}, f"Ожидался {{'ok': True}}, получен {data}"
        finally:
            with allure.step("Очистка: удаление курьера"):
                courier_id = self.api_client.get_courier_id(
                    payload["login"], payload["password"])
                if courier_id:
                    self.api_client.delete_courier(courier_id)

    @allure.story("Создание двух одинаковых курьеров")
    @allure.title("Попытка создать двух одинаковых курьеров")
    def test_create_two_identical_couriers(self, new_courier):
        login, password, first_name = new_courier
        payload = {"login": login, "password": password, "firstName": first_name}

        with allure.step("Попытка создать второго курьера с теми же данными"):
            response = self.api_client.create_courier(payload)

        with allure.step("Проверка статуса ответа (конфликт)"):
            assert response.status_code == 409, (
                f"Ожидался 409, получен {response.status_code}. Тело: {response.text}")

        with allure.step("Проверка тела ответа"):
            data = response.json()
            assert "message" in data, f"В ответе нет сообщения об ошибке: {data}"
            assert isinstance(data["message"], str), "Поле message должно быть строкой"

    @allure.story("Создание курьера")
    @allure.title("Попытка создания курьера с уже существующим логином (разные пароли)")
    def test_create_courier_with_existing_login(self, new_courier):
        login, _, _ = new_courier

        payload = self.make_payload(login=login, password="new_password_456", firstName="NewUser")

        with allure.step("Попытка создать курьера с тем же логином, но другим паролем"):
            response = self.api_client.create_courier(payload)

        with allure.step("Проверка статуса ответа"):
            assert response.status_code == 409, (
                f"Ожидался 409 (логин уже используется), "
                f"получен {response.status_code}. Тело: {response.text}")

        with allure.step("Проверка сообщения об ошибке"):
            data = response.json()
            assert "message" in data, f"В теле ответа нет сообщения об ошибке: {data}"
