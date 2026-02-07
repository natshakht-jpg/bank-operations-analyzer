import json
import logging
from typing import Dict, List


def simple_search(search_query: str, transactions_list: List[Dict]) -> str:
    """
    Простой поиск транзакций по запросу пользователя.

    Функция ищет указанную строку в полях "Описание" и "Категория"
    каждой транзакции. Поиск выполняется без учета регистра.

    Аргументы:
        search_query (str): Строка для поиска в транзакциях.
                           Если пустая строка, функция вернет пустой список.
        transactions_list (List[Dict]): Список транзакций, где каждая транзакция -
                                       словарь с полями "Описание", "Категория" и другими.

    Возвращает:
        str: JSON-строка со списком найденных транзакций.
             Если транзакции не найдены, возвращает пустой список в формате JSON.
    """
    # Логируем начало поиска
    logging.info(f"Начало поиска по запросу: '{search_query}'")

    # Для отладки выводим в консоль
    print(f"Функция simple_search вызвана с запросом: '{search_query}'")
    print(f"Количество транзакций для поиска: {len(transactions_list)}")

    # Список для найденных транзакций
    found_transactions = []

    # Перебираем все транзакции
    for transaction in transactions_list:
        # Получаем описание и категорию, если поля нет - пустая строка
        description = transaction.get("Описание", "")
        category = transaction.get("Категория", "")

        # Ищем запрос в описании ИЛИ категории
        # Без учета регистра: "Такси" и "такси" - одинаково
        # Проверяем, что запрос не пустой
        if search_query:
            # Преобразуем значения в строки на случай NaN/None
            desc_str = str(description) if description is not None else ""
            cat_str = str(category) if category is not None else ""

            # Приводим к нижнему регистру
            desc_lower = desc_str.lower()
            cat_lower = cat_str.lower()
            query_lower = search_query.lower()

            if (query_lower in desc_lower
                    or query_lower in cat_lower):
                found_transactions.append(transaction)

    # Логируем результат
    logging.info(f"Поиск завершен. Найдено транзакций: {len(found_transactions)}")
    print(f"Найдено транзакций: {len(found_transactions)}")

    # Преобразуем список в JSON-строку
    # ensure_ascii=False - чтобы русские буквы отображались правильно
    # indent=2 - красивое форматирование с отступами
    json_string = json.dumps(found_transactions, ensure_ascii=False, indent=2)

    return json_string
