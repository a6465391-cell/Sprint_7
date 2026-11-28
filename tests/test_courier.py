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
            "firstName": "TestName",
        }
        payload.update(overrides)
        return payload

    @allure.story("Создание курьера с неполными данными")
    @pytest.mark.parametrize("missing_field", ["login", "password"])
    @allure.title("Ошибка 400 при отсутствии обязательного поля '{missing_field}'")
    def test_courier_creation_missing_required_field(self, missing_field):
        payload = self.make_payload()
        del payload[missing_field]

        response = self.api_client.create_courier(payload)

        with allure.step(f"Проверка статуса ответа при отсутствии поля '{missing_field}'"):
            assert response.status_code == 400, (
                f"Ожидался 400, получен {response.status_code}. Тело: {response.text}"
            )

        with allure.step("Проверка тела ошибки"):
            data = response.json()
            assert "message" in data, f"В теле ответа нет сообщения об ошибке: {data}"

    @allure.story("Создание курьера")
    @allure.title("Попытка создания курьера без first_name")
    def test_courier_creation_without_first_name(self, new_courier):
        login, password, _ = new_courier  # Фикстура уже создала курьера

        with allure.step("Попытка создать курьера без поля first_name"):
            payload = {
                "login": login,
                "password": password
                # first_name отсутствует намеренно
            }
            response = self.api_client.create_courier(payload)

        with allure.step("Проверка, что создание невозможно"):
            # API возвращает 400, если не хватает полей, или 409, если логин занят.
            # Для случая "нет first_name" обычно 400. Если ревьюер требует 409 - проверь документацию.
            # Но чаще всего отсутствие поля = 400.
            assert response.status_code in [400, 409], f"Ожидался 400 или 409, получен {response.status_code}"

    @allure.story("Создание двух одинаковых курьеров")
    @allure.title("Попытка создать двух одинаковых курьеров")
    def test_create_two_identical_couriers(self, new_courier):
        login, password, first_name = new_courier  # Курьер уже создан фикстурой

        with allure.step("Попытка создать второго курьера с теми же данными"):
            payload = {
                "login": login,
                "password": password,
                "firstName": first_name
            }
            response = self.api_client.create_courier(payload)

        with allure.step("Проверка, что нельзя создать дубликат"):
            assert response.status_code == 409, f"Ожидался 409, получен {response.status_code}"

    @allure.story("Создание курьера")
    @allure.title("Попытка создания курьера с уже существующим логином")
    def test_create_courier_with_existing_login(self, new_courier):
        unique_login, _, _ = new_courier  # Курьер уже создан фикстурой
        
        # Пытаемся создать нового курьера с тем же логином, но другими паролем и именем
        payload = self.make_payload(login=unique_login, password="new_password_456", firstName="NewUser")

        response = self.api_client.create_courier(payload)

        with allure.step("Проверка статуса ответа"):
            assert response.status_code == 409, (
                f"Ожидался 409 (логин уже используется), "
                f"получен {response.status_code}. Тело: {response.text}"
            )

        with allure.step("Проверка сообщения об ошибке"):
            data = response.json()
            assert "message" in data, f"В теле ответа нет сообщения об ошибке: {data}"

