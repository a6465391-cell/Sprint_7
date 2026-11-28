# tests/test_create_order.py
import pytest
import allure
from api.api_client import APIClient

@allure.epic("API Яндекс Самокат")
@allure.feature("Заказы")
class TestCreateOrder:

    def setup_method(self):
        self.api_client = APIClient()

    @allure.story("Создание заказа с разными цветами")
    @pytest.mark.parametrize("payload, description", [
        ({"street": "ул. Ленина", "from": 1, "to": 10, "comment": "Тест", "color": ["BLACK"]}, "с цветом BLACK"),
        ({"street": "ул. Ленина", "from": 1, "to": 10, "comment": "Тест", "color": ["GREY"]}, "с цветом GREY"),
        ({"street": "ул. Ленина", "from": 1, "to": 10, "comment": "Тест", "color": ["BLACK", "GREY"]}, "с цветами BLACK и GREY"),
        ({"street": "ул. Ленина", "from": 1, "to": 10, "comment": "Тест"}, "без цвета")
    ])
    @allure.title("Создание заказа {description}")
    def test_create_order_with_colors(self, payload, description):
        with allure.step(f"Создание заказа {description}"):
            response = self.api_client.create_order(payload)

        with allure.step("Проверка статуса ответа"):
            assert response.status_code == 201, f"Ожидался 201, получен {response.status_code}. Тело: {response.text}"

        with allure.step("Проверка тела ответа"):
            data = response.json()
            assert "track" in data, "В ответе нет поля track"

