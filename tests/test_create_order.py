import pytest
import allure
from api.api_client import APIClient

@allure.epic("API Яндекс Самокат")
@allure.feature("Заказы")
class TestCreateOrder:

    def setup_method(self):
        self.api_client = APIClient()

    @allure.story("Создание заказа с разными цветами")
    @allure.title("Создание заказа {description}")
    @pytest.mark.parametrize("payload, description", [
        (
            {
                "firstName": "Иван",
                "lastName": "Иванов",
                "address": "ул. Ленина, 14 кв. 3",
                "metroStation": 4,
                "phone": "+7 800 100 00 00",
                "rentTime": 5,
                "deliveryDate": "2026-12-05",
                "comment": "Тест заказа BLACK",
                "color": ["BLACK"],
            },
            "с цветом BLACK",
        ),
        (
            {
                "firstName": "Иван",
                "lastName": "Иванов",
                "address": "ул. Ленина, 14 кв. 3",
                "metroStation": 4,
                "phone": "+7 800 100 00 00",
                "rentTime": 5,
                "deliveryDate": "2026-12-05",
                "comment": "Тест заказа GREY",
                "color": ["GREY"],
            },
            "с цветом GREY",
        ),
        (
            {
                "firstName": "Иван",
                "lastName": "Иванов",
                "address": "ул. Ленина, 14 кв. 3",
                "metroStation": 4,
                "phone": "+7 800 100 00 00",
                "rentTime": 5,
                "deliveryDate": "2026-12-05",
                "comment": "Тест заказа BLACK и GREY",
                "color": ["BLACK", "GREY"],
            },
            "с цветами BLACK и GREY",
        ),
        (
            {
                "firstName": "Иван",
                "lastName": "Иванов",
                "address": "ул. Ленина, 14 кв. 3",
                "metroStation": 4,
                "phone": "+7 800 100 00 00",
                "rentTime": 5,
                "deliveryDate": "2026-12-05",
                "comment": "Тест заказа без цвета",
            },
            "без цвета",
        ),
    ])
    def test_create_order_with_colors(self, created_order, payload, description):

        with allure.step(f"Создание заказа {description}"):
            response = self.api_client.create_order(payload)

        with allure.step("Проверка статуса ответа"):
            assert response.status_code == 201, (
                f"Ожидался 201, получен {response.status_code}. Тело: {response.text}"
            )

        with allure.step("Проверка тела ответа"):
            data = response.json()
            assert "track" in data, f"В ответе нет поля track: {data}"
            assert isinstance(data["track"], int), f"track должен быть числом: {data}"

        with allure.step("Регистрация заказа для очистки"):
            created_order["track"] = data["track"]

        with allure.step("Проверка номера заказа"):
            assert isinstance(created_order["track"], int), (
                f"Номер заказа должен быть числом: {created_order['track']}"
            )
