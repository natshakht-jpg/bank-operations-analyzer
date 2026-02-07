import json
import os
from typing import Dict, List, Optional

import pandas as pd
import requests

# Загрузка переменных окружения из .env (для API ключей)
try:  # pragma: no cover
    from dotenv import load_dotenv  # pragma: no cover
    load_dotenv()  # pragma: no cover
except ImportError:  # pragma: no cover
    pass  # pragma: no cover

from . import utils


def user_greeting(date_str: str) -> str:
    """
    Возвращает приветствие в зависимости от времени суток.

    Параметры:
        date_str: Строка с датой и временем в формате 'ГГГГ-ММ-ДД ЧЧ:ММ:СС'
                  или объект Timestamp

    Возвращает:
        Одно из приветствий: 'Доброе утро', 'Добрый день',
        'Добрый вечер' или 'Доброй ночи'
    """

    # Преобразуем date_str в строку, если это не строка
    if not isinstance(date_str, str):
        date_str = str(date_str)

    # 1. Разделяем строку по пробелу: получаем ['ГГГГ-ММ-ДД', 'ЧЧ:ММ:СС']
    # 2. Берём второй элемент [1] - это время 'ЧЧ:ММ:СС'
    time_part = date_str.split()[1]

    # 3. Разделяем время по двоеточию: получаем ['ЧЧ', 'ММ', 'СС']
    # 4. Берём первый элемент [0] - это часы в виде строки 'ЧЧ'
    # 5. Преобразуем строку в целое число
    hour = int(time_part.split(':')[0])

    # 6. Определяем приветствие по времени суток:
    #    Утро: с 6:00 до 11:59
    if 6 <= hour <= 11:
        return "Доброе утро"
    #    День: с 12:00 до 17:59
    elif 12 <= hour <= 17:
        return "Добрый день"
    #    Вечер: с 18:00 до 23:59
    elif 18 <= hour <= 23:
        return "Добрый вечер"
    #    Ночь: с 00:00 до 5:59
    else:
        return "Доброй ночи"


def cards_statistics(data: pd.DataFrame) -> List[Dict]:
    """
        Считает статистику по картам: последние 4 цифры, сумму расходов, кешбэк.

        Параметры:
            data: DataFrame с транзакциями за месяц

        Возвращает:
            Список словарей, каждый содержит:
            - last_digits: последние 4 цифры карты
            - total_spent: общая сумма расходов
            - cashback: кешбэк (1 рубль на каждые 100 рублей)
        """
    # 1. Получаем все уникальные номера карт из данных
    unique_cards = data['Номер карты'].unique()

    # 2. Создаём пустой список для хранения результатов
    result = []

    # 3. Проходим по каждой уникальной карте
    for card in unique_cards:
        # 4. Выбираем только строки для текущей карты
        #    data['Номер карты'] == card — создаёт булев массив (True/False)
        #    data[...] — выбирает только строки где True
        card_data = data[data['Номер карты'] == card]

        # 5. Считаем общую сумму расходов по этой карте
        #    .sum() складывает все значения в колонке 'Сумма платежа'
        total_spent = card_data['Сумма платежа'].sum()

        # 6. Считаем кешбэк: 1 рубль за каждые 100 рублей расходов
        cashback = total_spent / 100

        # 7. Создаём словарь с результатами для этой карты
        #    str(card)[-4:] — преобразуем номер в строку и берём последние 4 символа
        card_info = {
            'last_digits': str(card)[-4:],
            'total_spent': float(total_spent),
            'cashback': float(cashback)
        }

        # 8. Добавляем словарь в общий список результатов
        result.append(card_info)

    # 9. Возвращаем готовый список
    return result


def top_five_transactions(data: pd.DataFrame) -> List[Dict]:
    """
    Возвращает топ-5 транзакций по сумме платежа.

    Параметры:
        data: DataFrame с транзакциями за месяц

    Возвращает:
        Список из 5 словарей, каждый содержит:
        - date: дата операции в формате 'ДД.ММ.ГГГГ'
        - amount: сумма платежа
        - category: категория
        - description: описание
    """

    # Сортируем по убыванию суммы платежа
    sorted_data = data.sort_values(by='Сумма платежа', ascending=False)

    # Берем первые 5 строк
    top_5 = sorted_data.head(5)

    # Преобразуем в список словарей
    result = []
    for row in top_5.to_dict('records'):
        result.append({
            'date': row['Дата операции'].split()[0],
            'amount': row['Сумма платежа'],
            'category': row['Категория'],
            'description': row['Описание']
        })

    return result


def get_currency_rates(currencies: Optional[List[str]] = None) -> dict:
    """
    Получает актуальные курсы валют к RUB через API Layer.

    Параметры:
        currencies (list, optional): Список кодов валют.
                                     По умолчанию ['USD', 'EUR'].

    Возвращает:
        dict: Словарь, где ключи — коды валют,
              значения — курсы к RUB (float).
    """

    if currencies is None:
        currencies = ['USD', 'EUR']

    api_key = os.getenv('EXCHANGE_RATE_API_KEY')
    if not api_key:
        raise ValueError("API ключ не найден. Проверьте файл .env")

    rates = {}

    for currency in currencies:
        if currency == 'RUB':
            rates[currency] = 1.0
            continue

        try:
            url = f'https://api.apilayer.com/exchangerates_data/latest?base={currency}&symbols=RUB'
            headers = {'apikey': api_key}
            response = requests.get(url, headers=headers, timeout=5)

            if response.status_code == 200:
                data = response.json()
                # Проверяем, что ключ существует
                if 'rates' in data and 'RUB' in data['rates']:
                    rates[currency] = round(data['rates']['RUB'], 2)
                else:
                    print(f"Ошибка: нет курса RUB для {currency} в ответе")
                    rates[currency] = 0.0
            else:
                print(f"Ошибка API: статус {response.status_code} для {currency}")
                rates[currency] = 0.0

        except Exception as e:
            print(f"Исключение при запросе {currency}: {e}")
            rates[currency] = 0.0

    return rates


def main_page(date_time: str) -> str:
    """
    Главная функция для страницы «Главная».

    Принимает:
        date_time_str (str): Дата и время в формате 'YYYY-MM-DD HH:MM:SS'

    Возвращает:
        str: JSON-строка с данными для главной страницы
    """

    try:
        print(f"DEBUG: date_time тип = {type(date_time)}, значение = {date_time}")
        # Загружаем данные из Excel файла
        # Правильный путь к файлу (работает из любой папки)
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_dir)
        data_path = os.path.join(project_root, "data", "operations.xlsx")

        all_data = utils.loading_data(data_path)

        # Проверяем, что данные загрузились
        if all_data.empty:
            return json.dumps({"error": "Данные не загружены"}, ensure_ascii=False)

        # Оставляем только операции за нужный месяц
        month_data = utils.get_transactions_for_month(all_data, date_time)

        # Собираем все данные вместе
        response = {
            "greeting": user_greeting(date_time),
            "cards": cards_statistics(month_data),
            "top_transactions": top_five_transactions(month_data),
            "currency_rates": get_currency_rates(['USD', 'EUR']),
            "stock_prices": {
                "AAPL": 185.64,
                "AMZN": 172.50,
                "GOOGL": 150.32,
                "MSFT": 415.86,
                "TSLA": 195.71
            }
        }

        # Превращаем словарь в JSON строку
        return json.dumps(response, ensure_ascii=False, indent=2)

    except Exception as e:
        # Если произошла ошибка, возвращаем JSON с описанием ошибки
        return json.dumps({"error": str(e)}, ensure_ascii=False)
