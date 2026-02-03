import logging
import os

import pandas as pd

# Создаём логгер для записи сообщений о работе модуля
logger = logging.getLogger(__name__)


def loading_data(file_path: str) -> pd.DataFrame:
    """
        Функция принимает данные Excel-файла и возвращает данные в формате DataFrame

        Параметры:
            file_path: str  - путь к данным Excel-файла

        Возвращает:
            pd.DataFrame - таблица с данными
    """

    # Проверяем, что файл существует
    if os.path.exists(file_path):
        logger.info(f"Файл {file_path} найден, начинаю чтение")
        # Чтение данных из Excel-файла
        data = pd.read_excel(file_path)
        return data
    else:
        logger.error(f"Файл {file_path} не найден")
        return pd.DataFrame()


def get_transactions_for_month(data: pd.DataFrame, date_str: str) -> pd.DataFrame:
    """
    Фильтрует транзакции за месяц, на который выпадает указанная дата.

    Параметры:
        data: DataFrame со всеми транзакциями
        date_str: Строка с датой в формате 'ГГГГ-ММ-ДД ЧЧ:ММ:СС'

    Возвращает:
        DataFrame с транзакции с начала месяца до указанной даты
    """
    # 1. Разделяем дату и время для получения года и месяца
    date_only = date_str.split()[0]

    # 2. Разделяем дату на год, месяц и день
    parts = date_only.split('-')
    year = parts[0]  # Год
    month = parts[1]  # Месяц
    day = parts[2]  # День (не используется, но сохраняем для ясности структуры) # noqa: F841

    # 3. Получаем начало месяца (первое число месяца)
    start_date = year + "-" + month + "-01"  # Формируем строку "2021-12-01"
    start_date_dt = pd.to_datetime(start_date)  # Преобразуем в datetime

    # 4. Преобразуем входную дату в datetime (сохраняем время)
    full_date_dt = pd.to_datetime(date_str)  # "2021-12-20 14:30:00" -> Timestamp

    # 5. Создаем копию данных, чтобы не изменять исходный DataFrame
    data_copy = data.copy()

    # 6. Преобразуем колонку с датами операций из строки в datetime
    #    Формат даты в исходных данных: "дд.мм.гггг чч:мм:сс"
    data_copy['Дата операции'] = pd.to_datetime(
        data_copy['Дата операции'],
        format='%d.%m.%Y %H:%M:%S'
    )

    # 7. Фильтрация транзакций:
    #    - Дата операции >= первого числа месяца (начало периода)
    #    - Дата операции <= указанной даты (конец периода, ВКЛЮЧАЯ время)
    condition1 = data_copy['Дата операции'] >= start_date_dt
    condition2 = data_copy['Дата операции'] <= full_date_dt
    general_condition = condition1 & condition2

    # 8. Применяем фильтр
    filtered_data = data_copy[general_condition]

    # 9. Возвращаем отфильтрованные данные
    return filtered_data
