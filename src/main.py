"""
Главный модуль программы анализа банковских операций.
Реализует консольный интерфейс для работы со всеми функциями проекта.
"""

import json
import os
import sys
from datetime import datetime
from typing import List, Optional

from src.reports import spending_by_weekday
from src.services import simple_search

# Импортируем все функции из модулей
from src.utils import get_transactions_for_month, loading_data
from src.views import cards_statistics, get_currency_rates, main_page, top_five_transactions, user_greeting

# Добавляем путь к src в sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def show_main_menu() -> None:
    """Отображает главное меню программы."""
    print("\n" + "=" * 40)
    print("БАНКОВСКИЙ АНАЛИЗАТОР ОПЕРАЦИЙ")
    print("=" * 40)
    print("1. Полная сводка (main_page)")
    print("2. Приветствие по времени (user_greeting)")
    print("3. Поиск транзакций (simple_search)")
    print("4. Статистика по дням недели (spending_by_weekday)")
    print("5. Статистика по картам (cards_statistics)")
    print("6. Топ-5 транзакций (top_five_transactions)")
    print("7. Курсы валют (get_currency_rates)")
    print("8. Выход")
    print("=" * 40)


def main() -> None:
    """Запускает консольный интерфейс программы."""

    # Загрузка данных
    print("Загрузка данных...")

    # Правильный путь к файлу данных
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(current_dir)
    data_path = os.path.join(project_root, "data", "operations.xlsx")

    data = loading_data(data_path)

    if data.empty:
        print("Ошибка: файл данных не найден")
        return

    print(f"Загружено {len(data)} транзакций\n")

    # Главный цикл
    while True:
        show_main_menu()
        choice = input("\nВыберите действие (1-8): ").strip()

        if choice == "1":
            # main_page - использует несколько функций из views.py
            date_input = input("Введите дату (ГГГГ-ММ-ДД ЧЧ:ММ:СС): ").strip()
            if not date_input:
                date_input = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            result = main_page(date_input)

            # Сохраняем результат
            os.makedirs("reports", exist_ok=True)
            with open("reports/main_page_report.json", "w", encoding="utf-8") as f:
                f.write(result)

            print("Сводка сохранена в reports/main_page_report.json")

        elif choice == "2":
            # user_greeting
            date_input = input("Введите дату и время: ").strip()
            if not date_input:
                date_input = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            greeting = user_greeting(date_input)
            print(f"\n{greeting}!")

        elif choice == "3":
            # simple_search
            query = input("Введите слово для поиска: ").strip()
            transactions_list = data.to_dict(orient='records')

            result = simple_search(query, transactions_list)
            found_transactions = json.loads(result)

            print(f"\nНайдено транзакций: {len(found_transactions)}")

        elif choice == "4":
            # spending_by_weekday (уже с декоратором @report_decorator)
            date_input = input("Введите дату (ГГГГ-ММ-ДД): ").strip()
            if not date_input:
                date_input = datetime.now().strftime("%Y-%m-%d")

            result = spending_by_weekday(data, date_input)

            if len(result) > 0:
                print("\nСредние траты по дням недели:")
                for _, row in result.iterrows():
                    print(f"  {row['weekday_name']}: {row['average_spending']:.2f} руб.")
            print("Отчёт автоматически сохранён (декоратор report_decorator)")

        elif choice == "5":
            # cards_statistics
            date_input = input("Введите дату (ГГГГ-ММ-ДД ЧЧ:ММ:СС): ").strip()
            if not date_input:
                date_input = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            month_data = get_transactions_for_month(data, date_input)
            cards = cards_statistics(month_data)

            print(f"\nПроанализировано карт: {len(cards)}")
            for card in cards[:3]:
                print(f"  Карта ****{card['last_digits']}: {card['total_spent']:.2f} руб.")

        elif choice == "6":
            # top_five_transactions
            date_input = input("Введите дату (ГГГГ-ММ-ДД ЧЧ:ММ:СС): ").strip()
            if not date_input:
                date_input = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            month_data = get_transactions_for_month(data, date_input)
            top_transactions = top_five_transactions(month_data)

            print("\nТоп-5 транзакций за месяц:")
            for i, trans in enumerate(top_transactions, 1):
                print(f"{i}. {trans['description']} - {trans['amount']:.2f} руб.")

        elif choice == "7":
            # get_currency_rates
            currencies_input = input("Введите коды валют через пробел: ").strip()
            currencies: Optional[List[str]] = None

            if not currencies_input:
                currencies = ['USD', 'EUR']
            else:
                currencies = currencies_input.split()

            rates = get_currency_rates(currencies)

            print("\nКурсы валют к RUB:")
            for currency, rate in rates.items():
                print(f"  {currency}: {rate}")

        elif choice == "8":
            print("\nВыход из программы. До свидания!")
            break

        else:
            print("\nНеверный выбор. Попробуйте снова.")

        input("\nНажмите Enter для продолжения...")


if __name__ == "__main__":
    main()
