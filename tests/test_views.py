import json
import os
import sys

import pandas as pd
import pytest

import src.utils
from src.views import cards_statistics, get_currency_rates, main_page, top_five_transactions, user_greeting

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))


# Тестовые данные для функции user_greeting
@pytest.fixture
def greeting_test_data():
    """Набор тестовых данных для функции user_greeting."""
    return [
        ("2024-01-20 09:15:00", "Доброе утро"),
        ("2024-01-20 11:59:59", "Доброе утро"),
        ("2024-01-20 12:00:00", "Добрый день"),
        ("2024-01-20 14:30:00", "Добрый день"),
        ("2024-01-20 17:59:59", "Добрый день"),
        ("2024-01-20 18:00:00", "Добрый вечер"),
        ("2024-01-20 20:45:00", "Добрый вечер"),
        ("2024-01-20 23:59:59", "Добрый вечер"),
        ("2024-01-20 00:00:00", "Доброй ночи"),
        ("2024-01-20 03:00:00", "Доброй ночи"),
        ("2024-01-20 05:59:59", "Доброй ночи"),
    ]


@pytest.mark.parametrize("date_time, expected", [
    ("2024-01-20 09:15:00", "Доброе утро"),
    ("2024-01-20 14:30:00", "Добрый день"),
    ("2024-01-20 20:45:00", "Добрый вечер"),
    ("2024-01-20 03:00:00", "Доброй ночи"),
])
def test_user_greeting_basic_cases(date_time, expected):
    """Тестирование основных случаев функции user_greeting."""
    result = user_greeting(date_time)
    assert result == expected


def test_user_greeting_boundary_cases(greeting_test_data):
    """Тестирование граничных значений времени для user_greeting."""
    for date_time, expected in greeting_test_data:
        result = user_greeting(date_time)
        assert result == expected


def test_user_greeting_returns_string():
    """Тестирование, что user_greeting всегда возвращает строку."""
    test_cases = [
        "2024-01-20 09:15:00",
        "2024-01-20 14:30:00",
        "2024-01-20 20:45:00",
        "2024-01-20 03:00:00",
    ]
    for date_time in test_cases:
        result = user_greeting(date_time)
        assert isinstance(result, str)


def test_user_greeting_without_seconds():
    """Тестирование user_greeting с форматом без секунд."""
    try:
        result = user_greeting("2024-01-20 14:30")
        assert result in ["Доброе утро", "Добрый день", "Добрый вечер", "Доброй ночи"]
    except Exception as e:
        pytest.fail(f"Функция упала с ошибкой: {e}")


# Тестовые данные для функции cards_statistics
@pytest.fixture
def sample_card_transactions():
    """Набор тестовых данных для функции cards_statistics."""
    return pd.DataFrame({
        'Номер карты': ['1234567812345678', '1234567812345678', '8765432187654321', '9999888877776666'],
        'Сумма платежа': [1500.0, 2300.0, 500.0, 100.0],
        'Дата операции': ['15.12.2021 14:30:00', '16.12.2021 10:15:00', '17.12.2021 19:45:00', '18.12.2021 12:00:00'],
        'Категория': ['Супермаркет', 'Ресторан', 'Транспорт', 'Кафе'],
        'Описание': ['Ашан', 'Ресторан', 'Такси', 'Кофе']
    })


def test_cards_statistics_returns_list(sample_card_transactions):
    """Тестирование, что cards_statistics возвращает список."""
    result = cards_statistics(sample_card_transactions)
    assert isinstance(result, list)


def test_cards_statistics_correct_card_count(sample_card_transactions):
    """Тестирование корректного подсчета количества уникальных карт."""
    result = cards_statistics(sample_card_transactions)
    assert len(result) == 3


def test_cards_statistics_record_structure(sample_card_transactions):
    """Тестирование структуры записей, возвращаемых cards_statistics."""
    result = cards_statistics(sample_card_transactions)
    for record in result:
        assert 'last_digits' in record
        assert 'total_spent' in record
        assert 'cashback' in record
        assert isinstance(record['last_digits'], str)
        assert isinstance(record['total_spent'], float)
        assert isinstance(record['cashback'], float)


def test_cards_statistics_calculations(sample_card_transactions):
    """Тестирование правильности расчетов в cards_statistics."""
    result = cards_statistics(sample_card_transactions)
    for record in result:
        if record['last_digits'] == '5678':
            assert record['total_spent'] == 3800.0
            assert record['cashback'] == 38.0
            break


def test_cards_statistics_last_digits(sample_card_transactions):
    """Тестирование корректного извлечения последних 4 цифр карт."""
    result = cards_statistics(sample_card_transactions)
    expected_digits = ['5678', '4321', '6666']
    actual_digits = [record['last_digits'] for record in result]
    assert sorted(actual_digits) == sorted(expected_digits)


def test_cards_statistics_empty_data():
    """Тестирование cards_statistics с пустым DataFrame."""
    empty_df = pd.DataFrame(columns=['Номер карты', 'Сумма платежа', 'Дата операции', 'Категория', 'Описание'])
    result = cards_statistics(empty_df)
    assert result == []


# Тестовые данные для функции top_five_transactions
@pytest.fixture
def sample_transactions_for_top():
    """Набор тестовых данных для функции top_five_transactions."""
    return pd.DataFrame({
        'Сумма платежа': [100.0, 500.0, 1500.0, 2300.0, 50.0, 3000.0, 800.0],
        'Дата операции': ['15.12.2021 14:30:00', '16.12.2021 10:15:00', '17.12.2021 19:45:00',
                          '18.12.2021 12:00:00', '19.12.2021 09:00:00', '20.12.2021 15:30:00',
                          '21.12.2021 11:45:00'],
        'Категория': ['Кафе', 'Транспорт', 'Супермаркет', 'Ресторан', 'Кино', 'Техника', 'Одежда'],
        'Описание': ['Кофе', 'Такси', 'Ашан', 'Ресторан', 'Кинотеатр', 'Ноутбук', 'Футболка']
    })


def test_top_five_returns_list(sample_transactions_for_top):
    """Тестирование, что top_five_transactions возвращает список."""
    result = top_five_transactions(sample_transactions_for_top)
    assert isinstance(result, list)


def test_top_five_returns_five_or_less(sample_transactions_for_top):
    """Тестирование, что top_five_transactions возвращает не более пяти записей."""
    result = top_five_transactions(sample_transactions_for_top)
    assert len(result) == 5


def test_top_five_record_structure(sample_transactions_for_top):
    """Тестирование структуры записей, возвращаемых top_five_transactions."""
    result = top_five_transactions(sample_transactions_for_top)
    for record in result:
        assert 'date' in record
        assert 'amount' in record
        assert 'category' in record
        assert 'description' in record
        assert isinstance(record['date'], str)
        assert isinstance(record['amount'], (int, float))
        assert isinstance(record['category'], str)
        assert isinstance(record['description'], str)


def test_top_five_sorted_descending(sample_transactions_for_top):
    """Тестирование сортировки записей по убыванию суммы."""
    result = top_five_transactions(sample_transactions_for_top)
    amounts = [record['amount'] for record in result]
    for i in range(len(amounts) - 1):
        assert amounts[i] >= amounts[i + 1]


def test_top_five_correct_top_amounts(sample_transactions_for_top):
    """Тестирование выбора пяти самых больших сумм."""
    result = top_five_transactions(sample_transactions_for_top)
    actual_amounts = sorted([record['amount'] for record in result], reverse=True)
    expected_amounts = [3000.0, 2300.0, 1500.0, 800.0, 500.0]
    assert actual_amounts == expected_amounts


def test_top_five_date_format(sample_transactions_for_top):
    """Тестирование формата даты в записях top_five_transactions."""
    result = top_five_transactions(sample_transactions_for_top)
    for record in result:
        date_str = record['date']
        assert '.' in date_str
        parts = date_str.split('.')
        assert len(parts) == 3
        assert len(parts[0]) == 2
        assert len(parts[1]) == 2
        assert len(parts[2]) == 4


def test_top_five_with_few_transactions():
    """Тестирование top_five_transactions с малым количеством транзакций."""
    few_transactions = pd.DataFrame({
        'Сумма платежа': [100.0, 500.0, 1500.0],
        'Дата операции': ['15.12.2021 14:30:00', '16.12.2021 10:15:00', '17.12.2021 19:45:00'],
        'Категория': ['Кафе', 'Транспорт', 'Супермаркет'],
        'Описание': ['Кофе', 'Такси', 'Ашан']
    })
    result = top_five_transactions(few_transactions)
    assert len(result) == 3


def test_top_five_empty_data():
    """Тестирование top_five_transactions с пустым DataFrame."""
    empty_df = pd.DataFrame(columns=['Сумма платежа', 'Дата операции', 'Категория', 'Описание'])
    result = top_five_transactions(empty_df)
    assert result == []


# Тестовые данные для функции get_currency_rates
@pytest.fixture
def currency_codes():
    """Набор кодов валют для тестирования get_currency_rates."""
    return ['USD', 'EUR', 'GBP', 'JPY']


def test_get_currency_rates_returns_dict():
    """Тестирование, что get_currency_rates возвращает словарь."""
    result = get_currency_rates(['USD', 'EUR'])
    assert isinstance(result, dict)


def test_get_currency_returns_requested_currencies(currency_codes):
    """Тестирование, что в ответе присутствуют все запрошенные валюты."""
    result = get_currency_rates(currency_codes)
    for currency in currency_codes:
        assert currency in result


def test_currency_rates_are_numbers(currency_codes):
    """Тестирование, что курсы валют являются числами."""
    result = get_currency_rates(currency_codes)
    for currency, rate in result.items():
        if currency == 'RUB':
            continue
        assert isinstance(rate, (int, float))


def test_currency_rates_positive(currency_codes, monkeypatch):
    """Тестирование, что курсы валют положительные."""
    # Мокаем API, чтобы не зависеть от реального

    def mock_get(url, params=None, headers=None, timeout=10):
        class MockResponse:
            def __init__(self):
                self.status_code = 200

            def json(self):
                return {
                    "rates": {
                        "USD": 75.5,
                        "EUR": 85.0,
                        "GBP": 95.0,
                        "JPY": 0.65,
                        "RUB": 1.0
                    }
                }

            def raise_for_status(self):
                pass

        return MockResponse()

    monkeypatch.setattr(src.views.requests, 'get', mock_get)

    result = get_currency_rates(currency_codes)
    for currency, rate in result.items():
        if currency == 'RUB':
            assert rate == 1.0
        else:
            assert rate > 0


def test_rub_rate_is_one():
    """Тестирование, что курс RUB к RUB всегда равен 1.0."""
    result = get_currency_rates(['RUB'])
    assert 'RUB' in result
    assert result['RUB'] == 1.0


def test_get_currency_rates_default():
    """Тестирование работы get_currency_rates без параметров."""
    result = get_currency_rates()
    assert isinstance(result, dict)
    assert 'USD' in result
    assert 'EUR' in result
    assert len(result) >= 2


def test_get_currency_rates_single_currency():
    """Тестирование работы get_currency_rates с одной валютой."""
    result = get_currency_rates(['USD'])
    assert isinstance(result, dict)
    assert 'USD' in result
    assert len(result) == 1


def test_currency_rates_reasonable_range(currency_codes, monkeypatch):
    """Тестирование, что курсы валют находятся в разумном диапазоне."""
    # Мокаем API, чтобы не зависеть от реального

    def mock_get(url, params=None, headers=None, timeout=10):
        class MockResponse:
            def __init__(self):
                self.status_code = 200

            def json(self):
                return {
                    "rates": {
                        "USD": 75.5,
                        "EUR": 85.0,
                        "GBP": 95.0,
                        "JPY": 0.65,
                        "RUB": 1.0
                    }
                }

            def raise_for_status(self):
                pass

        return MockResponse()

    monkeypatch.setattr(src.views.requests, 'get', mock_get)

    result = get_currency_rates(currency_codes)
    for currency, rate in result.items():
        if currency == 'RUB':
            continue
        assert 0.01 < rate < 200


def test_get_currency_rates_exception_handling(monkeypatch):
    """Тестирование обработки исключений в get_currency_rates."""

    def mock_get(*args, **kwargs):
        raise Exception("Тестовая ошибка сети")

    import src.views
    monkeypatch.setattr(src.views.requests, 'get', mock_get)
    result = get_currency_rates(['USD', 'EUR'])
    assert 'USD' in result
    assert 'EUR' in result


def test_main_page_exception_handling(monkeypatch):
    """Тест обработки исключений в main_page"""

    # Мокаем get_currency_rates, чтобы вызвать исключение
    def mock_get_currency_rates(codes=None):
        raise Exception("Тестовая ошибка")

    monkeypatch.setattr(src.views, 'get_currency_rates', mock_get_currency_rates)

    # Вызываем main_page с корректной датой
    result = main_page("2024-01-20 14:30:00")
    data = json.loads(result)

    # Проверяем, что в ответе есть ошибка
    assert "error" in data
    # Проверяем конкретный текст ошибки
    assert data["error"] == "Тестовая ошибка"


def test_get_currency_rates_missing_rates_key(monkeypatch):
    """Тест, когда в ответе API нет ключа 'rates' или 'RUB'."""

    def mock_get(url, params=None, headers=None, timeout=10):
        class MockResponse:
            def __init__(self):
                self.status_code = 200

            def json(self):
                # Возвращаем ответ БЕЗ ключа 'rates' или с пустыми 'rates'
                return {
                    "success": True,
                    # Нет ключа 'rates' или он пустой
                    # "rates": {}  # Вариант 1: пустой словарь rates
                    # Вариант 2: вообще нет ключа rates
                }

            def raise_for_status(self):
                pass

        return MockResponse()

    monkeypatch.setattr(src.views.requests, 'get', mock_get)

    # Вызываем get_currency_rates
    result = get_currency_rates(['USD', 'EUR'])

    # Проверяем, что курсы установлены в 0.0 при ошибке
    assert 'USD' in result
    assert 'EUR' in result
    assert result['USD'] == 0.0  # Должно быть 0.0 из-за ошибки в строках 167-168
    assert result['EUR'] == 0.0


def test_main_page_empty_data(monkeypatch):
    """Проверяем main_page, когда нет данных (пустой DataFrame)"""

    # Исправление: добавляем обязательный аргумент file_path
    def mock_loading_data(file_path='operations.xlsx'):
        return pd.DataFrame()

    def mock_user_greeting(date_time):
        return "Тест"

    monkeypatch.setattr(src.utils, 'loading_data', mock_loading_data)
    monkeypatch.setattr(src.views, 'user_greeting', mock_user_greeting)

    result = main_page("2024-01-20 14:30:00")
    data = json.loads(result)

    assert "error" in data
    assert data["error"] == "Данные не загружены"


def test_main_page_successful_execution(monkeypatch):
    """Проверяем успешную работу main_page с нормальными данными"""

    test_data = pd.DataFrame({
        'Номер карты': ['1234567812345678'],
        'Сумма платежа': [1000.0],
        'Дата операции': ['15.12.2021 14:30:00'],
        'Категория': ['Тест'],
        'Описание': ['Тест']
    })

    # Исправление: добавляем обязательный аргумент file_path
    def mock_loading_data(file_path='operations.xlsx'):
        return test_data

    def mock_user_greeting(date_time):
        return "Добрый день"

    def mock_cards_statistics(df):
        return [{"last_digits": "5678", "total_spent": 1000.0, "cashback": 10.0}]

    def mock_top_five_transactions(df):
        return [{"date": "15.12.2021", "amount": 1000.0, "category": "Тест", "description": "Тест"}]

    def mock_get_currency_rates(codes=None):
        return {"USD": 75.5, "EUR": 85.0, "RUB": 1.0}

    monkeypatch.setattr(src.utils, 'loading_data', mock_loading_data)
    monkeypatch.setattr(src.views, 'user_greeting', mock_user_greeting)
    monkeypatch.setattr(src.views, 'cards_statistics', mock_cards_statistics)
    monkeypatch.setattr(src.views, 'top_five_transactions', mock_top_five_transactions)
    monkeypatch.setattr(src.views, 'get_currency_rates', mock_get_currency_rates)

    result = main_page("2024-01-20 14:30:00")
    data = json.loads(result)

    assert "greeting" in data
    assert "cards" in data
    assert "top_transactions" in data
    assert "currency_rates" in data
    assert data["greeting"] == "Добрый день"
    assert len(data["cards"]) == 1
    assert len(data["top_transactions"]) == 1
    assert "USD" in data["currency_rates"]


def test_main_page_coverage_simple():
    """Простой тест для покрытия main_page."""
    # Вызываем функцию
    result = main_page("2024-01-01 12:00:00")

    # Проверяем, что возвращается строка
    assert isinstance(result, str)
    assert result != ""


def test_user_greeting_with_timestamp():
    """Тест user_greeting с передачей Timestamp вместо строки."""

    # Создаем Timestamp объект
    timestamp = pd.Timestamp("2024-01-20 14:30:00")

    # Вызываем user_greeting с Timestamp
    result = user_greeting(timestamp)

    # Проверяем, что функция работает
    assert result in ["Доброе утро", "Добрый день", "Добрый вечер", "Доброй ночи"]
    assert result == "Добрый день"  # 14:30 - это день


def test_get_currency_rates_api_error(monkeypatch):
    """Тест, когда API возвращает ошибку (статус не 200)."""

    def mock_get(url, params=None, headers=None, timeout=10):
        class MockResponse:
            def __init__(self):
                self.status_code = 500  # Ошибка сервера

            def json(self):
                return {}

            def raise_for_status(self):
                raise Exception("500 Server Error")

        return MockResponse()

    monkeypatch.setattr(src.views.requests, 'get', mock_get)

    result = get_currency_rates(['USD', 'EUR'])

    # Проверяем, что курсы установлены в 0.0 при ошибке
    assert 'USD' in result
    assert 'EUR' in result
    assert result['USD'] == 0.0
    assert result['EUR'] == 0.0


def test_get_currency_rates_missing_api_key():
    """Тест обработки отсутствия API ключа в .env.

    Проверяет, что функция get_currency_rates корректно
    выбрасывает ValueError при отсутствии API ключа.
    """

    # Сохраняем текущее значение ключа (если есть)
    original_key = os.getenv('EXCHANGE_RATE_API_KEY')

    try:
        # Временно удаляем ключ из окружения
        if 'EXCHANGE_RATE_API_KEY' in os.environ:
            del os.environ['EXCHANGE_RATE_API_KEY']

        # Пытаемся вызвать функцию - должна выбросить ValueError
        from src.views import get_currency_rates

        with pytest.raises(ValueError) as exc_info:
            get_currency_rates(['USD'])

        # Проверяем текст ошибки
        assert "API ключ не найден" in str(exc_info.value)
        assert "Проверьте файл .env" in str(exc_info.value)

    finally:
        # Восстанавливаем оригинальный ключ
        if original_key is not None:
            os.environ['EXCHANGE_RATE_API_KEY'] = original_key
        elif 'EXCHANGE_RATE_API_KEY' in os.environ:
            del os.environ['EXCHANGE_RATE_API_KEY']
