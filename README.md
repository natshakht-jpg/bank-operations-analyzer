# Банковский анализатор операций

Python-приложение для анализа банковских транзакций с консольным интерфейсом.

## Функциональности
- Анализ трат по дням недели за 3 месяца
- Статистика по банковским картам (расходы, кешбэк)
- Поиск транзакций по описанию или категории
- Топ-5 транзакций за месяц
- Курсы валют через API
- Приветствие по времени суток

## Установка и запуск
```
git clone <репозиторий>
cd bank-operations-analyzer
pip install -r requirements.txt
python src/main.py
```

## Структура проекта
```
.
├── src
│ ├── __init__.py
│ ├── utils.py
│ ├── main.py
│ ├── views.py
│ ├── reports.py
│ └── services.py
├── data
│ ├── operations.xlsx
├── tests
│ ├── __init__.py
│ ├── test_utils.py
│ ├── test_views.py
│ ├── test_reports.py
│ └── test_services.py
├── user_settings.json
├── .venv/
├── .env
├── .env_template
├── .git/
├── .idea/
├── .flake8
├── .gitignore
├── pyproject.toml
├── poetry.lock
└── README.md
```

## Тестирование
```
# Все тесты (63 теста)
pytest

# Coverage 100%
pytest --cov=src

# Линтеры
isort --check-only src/ tests/
flake8 src/ tests/
mypy src/ --ignore-missing-imports
```

## Результаты

- 63 теста - все проходят
- 100% coverage для всех модулей
- Линтеры: isort, flake8, mypy - пройдены
- Типизация: добавлены аннотации типов

## Использование

Запуск: python src/main.py

Меню:
1. Полная сводка
2. Приветствие по времени
3. Поиск транзакций
4. Траты по дням недели
5. Статистика по картам
6. Топ-5 транзакций
7. Курсы валют
8. Выход

## Требования

- Python 3.8+
- Зависимости: pandas, requests, pytest
- API ключ для курсов валют (опционально)

Курсовой проект. Все функции реализованы и протестированы.

echo "" >> README.md

