"""
reports.py - модуль для генерации отчетов по транзакциям
"""
# Импортируем библиотеки
import json  # Для работы с JSON форматом
import logging  # Для записи логов
from datetime import datetime  # Для работы с датами
from typing import Any, Callable, Optional  # Аннотации типов

import pandas as pd  # Для работы с табличными данными

# Настройка логирования - вывод информационных сообщений в консоль
logging.basicConfig(level=logging.INFO)


def report_decorator(func: Callable) -> Callable:
    """
    Декоратор без параметров для сохранения отчетов.
    Создает файл с именем report_имяфункции.json
    """

    def wrapper(*args: Any, **kwargs: Any) -> Any:
        # Вызываем оригинальную функцию
        result = func(*args, **kwargs)

        # Генерируем имя файла на основе имени функции
        filename = f"report_{func.__name__}.json"

        # Сохраняем результат в JSON файл
        with open(filename, 'w', encoding='utf-8') as f:
            # DataFrame -> список словарей -> JSON
            json.dump(result.to_dict(orient='records'), f, indent=2)

        # Логируем факт сохранения
        logging.info(f"Отчет сохранен в {filename}")

        # Возвращаем результат оригинальной функции
        return result

    return wrapper


def report_decorator_with_name(filename: str) -> Callable:
    """
    Декоратор с параметром (имя файла) для сохранения отчетов.
    Сохраняет результат в указанный файл.
    """

    def decorator(func: Callable) -> Callable:
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            # Вызываем оригинальную функцию
            result = func(*args, **kwargs)

            # Сохраняем в переданный файл
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(result.to_dict(orient='records'), f, indent=2)

            logging.info(f"Отчет сохранен в {filename}")
            return result

        return wrapper

    return decorator


@report_decorator
def spending_by_weekday(transactions: pd.DataFrame, date: Optional[str] = None) -> pd.DataFrame:
    """
    Рассчитывает средние траты по дням недели за последние 3 месяца.
    """
    # 1. Определение даты
    if date:
        current_date = datetime.strptime(date, '%Y-%m-%d')
    else:
        current_date = datetime.now()

    logging.info(f"Дата анализа: {current_date.date()}")

    # 2. 3 месяца назад
    current_pd = pd.Timestamp(current_date)
    three_months_ago = current_pd - pd.DateOffset(months=3)

    # 3. Подготовка данных
    df = transactions.copy()
    df['date'] = pd.to_datetime(df['Дата операции'], dayfirst=True, format='%d.%m.%Y %H:%M:%S')

    # 4. Фильтрация
    mask = (df['date'] >= three_months_ago) & (df['date'] <= current_pd)
    filtered = df[mask]

    # 5. Проверка на пустоту
    if len(filtered) == 0:
        return pd.DataFrame(columns=['weekday', 'weekday_name', 'average_spending'])

    # 6. Добавление дня недели
    filtered['weekday'] = filtered['date'].dt.dayofweek
    filtered['weekday_name'] = filtered['date'].dt.day_name()

    # 7. Группировка и расчет
    result = (filtered
              .groupby(['weekday', 'weekday_name'])['Сумма платежа']  # ← ИСПРАВЛЕНО
              .mean()
              .reset_index()
              .rename(columns={'Сумма платежа': 'average_spending'})  # ← ИСПРАВЛЕНО
              .sort_values('weekday'))

    return result
