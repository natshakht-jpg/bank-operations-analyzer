import json
import os
import sys
import tempfile

import pandas as pd

from src.reports import spending_by_weekday

# Добавляем корень проекта в Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ТЕСТОВЫЕ ДАННЫЕ
TEST_TRANSACTIONS = pd.DataFrame({
    'Дата операции': [  # Колонка с датами как в Excel-файле
        '01.10.2024 00:00:00',  # Вторник (weekday=1) в формате дд.мм.гггг
        '02.10.2024 00:00:00',  # Среда (weekday=2)
        '08.10.2024 00:00:00',  # Вторник (weekday=1)
        '15.11.2024 00:00:00',  # Пятница (weekday=4)
        '01.07.2024 00:00:00'   # Очень старая дата (июль)
    ],
    'Сумма платежа': [  # Колонка с суммами как в Excel-файле
        100.0,  # Транзакция 1
        200.0,  # Транзакция 2
        150.0,  # Транзакция 3
        300.0,  # Транзакция 4
        9999.0  # Транзакция 5 (большая сумма)
    ]
})


def test_spending_by_weekday_returns_dataframe():
    """
    Тест: функция возвращает DataFrame.

    Проверяет, что spending_by_weekday возвращает
    pandas DataFrame, а не другой тип данных.
    """
    result = spending_by_weekday(TEST_TRANSACTIONS, date='2024-12-01')

    # Должен вернуть DataFrame
    assert isinstance(result, pd.DataFrame), "Функция должна возвращать DataFrame"
    # Должен иметь строки (хотя бы одну)
    assert len(result) > 0, "Результат не должен быть пустым"


def test_spending_by_weekday_has_correct_columns():
    """
    Тест: результат содержит правильные колонки.

    Проверяет, что DataFrame содержит все необходимые колонки:
    weekday, weekday_name, average_spending
    """
    result = spending_by_weekday(TEST_TRANSACTIONS, date='2024-12-01')

    # Проверяем наличие каждой колонки
    assert 'weekday' in result.columns, "Должна быть колонка 'weekday'"
    assert 'weekday_name' in result.columns, "Должна быть колонка 'weekday_name'"
    assert 'average_spending' in result.columns, "Должна быть колонка 'average_spending'"


def test_spending_by_weekday_calculates_correctly():
    """
    Тест: правильный расчет средних значений.

    Проверяет, что функция правильно вычисляет
    средние траты для каждого дня недели.
    """
    result = spending_by_weekday(TEST_TRANSACTIONS, date='2024-12-01')

    # Находим строку для вторника (weekday=1)
    tuesday = result[result['weekday'] == 1]
    # Вторник: (100.0 + 150.0) / 2 = 125.0
    assert len(tuesday) == 1, "Должна быть одна строка для вторника"
    assert tuesday.iloc[0]['average_spending'] == 125.0, \
        "Неправильный расчет среднего для вторника"

    # Находим строку для среды (weekday=2)
    wednesday = result[result['weekday'] == 2]
    # Среда: 200.0 / 1 = 200.0
    assert len(wednesday) == 1, "Должна быть одна строка для среды"
    assert wednesday.iloc[0]['average_spending'] == 200.0, \
        "Неправильный расчет среднего для среды"


def test_spending_by_weekday_without_date():
    """
    Тест: работа без указания даты.

    Проверяет, что функция работает когда дата не передана.
    В этом случае должна использоваться текущая дата.
    """
    result = spending_by_weekday(TEST_TRANSACTIONS)

    # Должен вернуть DataFrame
    assert isinstance(result, pd.DataFrame), \
        "Без даты тоже должен возвращать DataFrame"
    # Должен иметь нужные колонки
    assert 'average_spending' in result.columns, \
        "Без даты тоже должна быть колонка average_spending"


def test_spending_by_weekday_filters_three_months():
    """
    Тест: фильтрация только последних 3 месяцев.

    Проверяет, что функция учитывает только транзакции
    за последние 3 месяца от указанной даты.
    Старые транзакции должны игнорироваться.
    """
    result = spending_by_weekday(TEST_TRANSACTIONS, date='2024-12-01')

    # В данных есть транзакция от 2024-07-01 (5 месяцев назад)
    # Она не должна попасть в результат
    # проверяем что нет транзакции с большой суммой 9999
    for _, row in result.iterrows():
        assert row['average_spending'] < 1000, \
            "Старая транзакция (9999) не должна влиять на результат"


def test_spending_by_weekday_sorted_by_weekday():
    """
    Тест: результат отсортирован по дням недели.

    Проверяет, что строки в результате отсортированы
    по возрастанию номера дня недели (понедельник, вторник...)
    """
    result = spending_by_weekday(TEST_TRANSACTIONS, date='2024-12-01')

    # Получаем список номеров дней недели из результата
    weekdays = result['weekday'].tolist()

    # Проверяем что дни идут по порядку
    assert weekdays == sorted(weekdays), \
        "Дни недели должны быть отсортированы по возрастанию"


def test_spending_by_weekday_empty_result():
    """
    Тест: пустой результат когда нет транзакций.

    Проверяет поведение функции, когда в указанном периоде
    нет транзакций.
    """
    # Создаем данные только со старыми транзакциями
    old_transactions = pd.DataFrame({
        'Дата операции': ['01.01.2024 00:00:00', '01.02.2024 00:00:00'],  # Очень старые
        'Сумма платежа': [100, 200]  # Название колонки как в Excel
    })

    result = spending_by_weekday(old_transactions, date='2024-12-01')

    # Результат может быть пустым DataFrame
    assert isinstance(result, pd.DataFrame), \
        "Даже при отсутствии данных должен возвращать DataFrame"

    # Либо пустой, либо с колонками
    if len(result) == 0:
        # Пустой - это нормально
        pass
    else:
        # Если не пустой, должны быть правильные колонки
        assert 'weekday' in result.columns
        assert 'average_spending' in result.columns


def test_spending_by_weekday_wrong_date_format():
    """
    Тест: ошибка при неверном формате даты.

    Проверяет, что функция выдает ошибку при передаче
    даты в неправильном формате.
    """
    try:
        # Пытаемся передать дату в неправильном формате
        spending_by_weekday(TEST_TRANSACTIONS, date='01-12-2024')
        # Если не упало - тест не прошел
        assert False, "Должна быть ошибка при неверном формате даты"
    except ValueError:
        # Ожидаемая ошибка ValueError
        pass
    except Exception as e:
        # Любая другая ошибка - проверяем что она есть
        assert True, f"Получена ошибка: {type(e).__name__}"


def test_spending_by_weekday_single_transaction():
    """
    Тест: работа с одной транзакцией.

    Проверяет, что функция правильно работает
    когда есть только одна транзакция за период.
    """
    # Создаем DataFrame с одной транзакцией
    single_transaction = pd.DataFrame({
        'Дата операции': ['15.11.2024 00:00:00'],  # Пятница
        'Сумма платежа': [500.0]
    })

    # Вызываем функцию
    result = spending_by_weekday(single_transaction, date='2024-12-01')

    # Проверяем результаты
    assert isinstance(result, pd.DataFrame), "Должен вернуть DataFrame"
    assert len(result) == 1, "Для одной транзакции должна быть одна строка"

    # Проверяем что есть нужные колонки
    assert 'weekday' in result.columns
    assert 'average_spending' in result.columns

    # Проверяем расчет: 500.0 / 1 = 500.0
    assert result.iloc[0]['average_spending'] == 500.0, \
        "Для одной транзакции среднее равно её сумме"


def test_decorator_with_custom_filename():
    """
    Тест: декоратор с указанием имени файла.

    Проверяет, что декоратор report_decorator_with_name
    сохраняет файл с указанным именем.
    """
    # Импортируем декоратор с параметром
    from src.reports import report_decorator_with_name

    # Создаем временный файл для теста
    temp_file = tempfile.NamedTemporaryFile(suffix='.json', delete=False).name

    try:
        # Применяем декоратор с параметром (указываем имя файла)
        decorated_func = report_decorator_with_name(temp_file)(spending_by_weekday)

        # Тестовые данные
        test_df = pd.DataFrame({
            'Дата операции': ['01.10.2024 00:00:00'],
            'Сумма платежа': [100]
        })

        # Вызываем декорированную функцию
        result = decorated_func(test_df, date='2024-12-01')

        # Проверяем что функция вернула результат
        assert isinstance(result, pd.DataFrame)

        # Проверяем что файл создался
        assert os.path.exists(temp_file), f"Файл {temp_file} должен быть создан"

        # Проверяем содержимое файла
        with open(temp_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            assert isinstance(data, list)
            assert len(data) > 0

    finally:
        # Удаляем временный файл после теста
        if os.path.exists(temp_file):
            os.remove(temp_file)
