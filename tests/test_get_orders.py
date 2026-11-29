import allure
from api.api_client import APIClient

@allure.epic("API Яндекс Самокат")
@allure.feature("Заказы")
class TestGetOrders:

    def setup_method(self):
        self.api_client = APIClient()

    @allure.story("Получение списка заказов")
    @allure.title("Успешное получение списка заказов (структура ответа)")
    def test_get_orders_list_success(self):
        with allure.step("Получение списка заказов"):
            response = self.api_client.get_orders()

        with allure.step("Проверка статуса ответа"):
            assert response.status_code == 200, (
                f"Ожидался статус 200, получен {response.status_code}. Тело: {response.text}"
            )

        with allure.step("Проверка структуры ответа"):
            data = response.json()
            assert "orders" in data, f"В ответе нет ключа 'orders': {data}"
            assert isinstance(data["orders"], list), (
                f"'orders' не является списком: {type(data['orders'])}"
            )

    @allure.story("Список заказов")
    @allure.title("Получение списка заказов (структура ответа)")
    def test_get_orders_after_creation(self, created_order):
        payload = {
            "firstName": "Иван",
            "lastName": "Иванов",
            "address": "ул. Ленина, 14 кв. 3",
            "metroStation": 4,
            "phone": "+7 800 100 00 00",
            "rentTime": 5,
            "deliveryDate": "2026-12-05",
            "comment": "Тест списка заказов",
        }

        with allure.step("Создание заказа"):
            response = self.api_client.create_order(payload)
            assert response.status_code == 201, (
                f"Ожидался 201, получен {response.status_code}. Тело: {response.text}"
            )
            track = response.json()["track"]

        with allure.step("Регистрация заказа для очистки"):
            created_order["track"] = track

        with allure.step("Получение списка заказов"):
            list_response = self.api_client.get_orders()

        with allure.step("Проверка статуса ответа"):
            assert list_response.status_code == 200, (
                f"Ожидался 200, получен {list_response.status_code}. Тело: {list_response.text}"
            )

        with allure.step("Проверка структуры списка"):
            data = list_response.json()
            assert isinstance(data.get("orders"), list), (
                f"'orders' не является списком: {data}"
            )


