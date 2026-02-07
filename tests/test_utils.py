import os
import sys

import pandas as pd
import pytest

from src.utils import get_transactions_for_month, loading_data

# Добавляем src в путь
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))


# ФИКСТУРА 1: Тестовый DataFrame с транзакциями
@pytest.fixture
def sample_transactions():
    """Тестовый DataFrame для тестирования фильтрации."""
    return pd.DataFrame({
        'Дата операции': [
            '01.12.2021 10:00:00',
            '15.12.2021 14:30:00',
            '20.12.2021 09:15:00',
            '25.12.2021 18:45:00',
            '01.01.2022 12:00:00',  # Другой месяц
            '10.01.2022 16:20:00'  # Другой месяц
        ],
        'Сумма платежа': [100.0, 200.0, 300.0, 400.0, 500.0, 600.0],
        'Номер карты': ['1111', '2222', '3333', '4444', '5555', '6666'],
        'Категория': ['Еда', 'Транспорт', 'Развлечения', 'Покупки', 'Кафе', 'Такси'],
        'Описание': ['Продукты', 'Метро', 'Кино', 'Одежда', 'Кофе', 'Такси']
    })


# ТЕСТ 1: loading_data с существующим файлом
def test_loading_data_existing_file():
    """Тест загрузки существующего файла operations.xlsx."""
    # Используем наш реальный файл
    data_path = os.path.join('data', 'operations.xlsx')

    if os.path.exists(data_path):
        result = loading_data(data_path)
        assert isinstance(result, pd.DataFrame)
        assert not result.empty
        print(f"✅ Файл загружен, строк: {len(result)}")
    else:
        print("⚠ Файл operations.xlsx не найден, тест пропущен")
        pytest.skip("Файл operations.xlsx не существует")


# ТЕСТ 2: loading_data с несуществующим файлом
def test_loading_data_nonexistent_file():
    """Тест загрузки несуществующего файла."""
    result = loading_data("не_существует.xls")
    assert isinstance(result, pd.DataFrame)
    assert result.empty  # Должен вернуть пустой DataFrame


# ТЕСТ 3: get_transactions_for_month - основная фильтрация
def test_get_transactions_for_month_basic(sample_transactions):
    """Тест основной фильтрации по месяцу."""
    result = get_transactions_for_month(sample_transactions, "2021-12-20 14:30:00")

    assert isinstance(result, pd.DataFrame)

    # Должно остаться 3 транзакции (01.12, 15.12, 20.12)
    assert len(result) == 3

    # Проверяем, что все даты в декабре 2021 (теперь это Timestamp!)
    for date in result['Дата операции']:
        assert date.month == 12
        assert date.year == 2021


# ТЕСТ 4: get_transactions_for_month - начало месяца
def test_get_transactions_for_month_start(sample_transactions):
    """Тест фильтрации на 1-е число месяца."""
    # Изменяем время на 10:00:01, чтобы включить транзакцию в 10:00:00
    result = get_transactions_for_month(sample_transactions, "2021-12-01 10:00:01")

    # На 1 декабря должна быть 1 транзакция
    assert len(result) == 1
    assert result['Дата операции'].iloc[0].strftime('%d.%m.%Y %H:%M:%S') == '01.12.2021 10:00:00'


# ТЕСТ 5: get_transactions_for_month - конец месяца
def test_get_transactions_for_month_end(sample_transactions):
    """Тест фильтрации на конец месяца."""
    result = get_transactions_for_month(sample_transactions, "2021-12-31 23:59:59")

    # Все 4 транзакции декабря
    assert len(result) == 4


# ТЕСТ 6: get_transactions_for_month - другой месяц
def test_get_transactions_for_month_other_month(sample_transactions):
    """Тест фильтрации для другого месяца."""
    result = get_transactions_for_month(sample_transactions, "2022-01-15 12:00:00")

    # 2 транзакции января (до 15 января)
    assert len(result) == 2

    # Проверяем месяц и год (теперь это Timestamp!)
    for date in result['Дата операции']:
        assert date.month == 1
        assert date.year == 2022


# ТЕСТ 7: get_transactions_for_month - пустой результат
def test_get_transactions_for_month_no_data(sample_transactions):
    """Тест, когда нет данных за период."""
    result = get_transactions_for_month(sample_transactions, "2020-01-01 00:00:00")

    # Пустой DataFrame
    assert isinstance(result, pd.DataFrame)
    assert len(result) == 0


# ТЕСТ 8: get_transactions_for_month - сохраняет структуру данных
def test_get_transactions_for_month_structure(sample_transactions):
    """Тест, что результат имеет правильную структуру."""
    result = get_transactions_for_month(sample_transactions, "2021-12-20 14:30:00")

    # Проверяем все колонки
    expected_columns = ['Дата операции', 'Сумма платежа', 'Номер карты', 'Категория', 'Описание']
    for column in expected_columns:
        assert column in result.columns


def test_loading_data_file_not_found():
    """Тест: что происходит, когда файла нет"""

    # Пробуем загрузить файл, которого нет
    result = loading_data("файла_нет.xls")

    # Проверяем, что вернулся пустой DataFrame
    assert result.empty
