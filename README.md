# Банковский анализатор операций

Python-приложение для анализа банковских транзакций.

## Задания

### Задание 1: Утилиты (`src/utils.py`)
Загрузка данных из JSON файлов, фильтрация транзакций по месяцам.

### Задание 2: Сервисы (`src/services.py`) 
Поиск транзакций по описанию или категории. Регистронезависимый поиск.

### Задание 3: Отчеты (`src/reports.py`) ВЫПОЛНЕНО
- **Декораторы**: `report_decorator` и `report_decorator_with_name()`
- **Функция**: `spending_by_weekday()` - средние траты по дням недели за 3 месяца
- **Тесты**: 10 тестов, 100% покрытие кода

### Задание 4: Веб-интерфейс (`src/views.py`)
Приветствие по времени суток, статистика по картам, топ-5 транзакций, курсы валют.

## Тестирование
```
# Запуск всех тестов (62 теста)
pytest tests/ -v

# Проверка покрытия
pytest --cov=src --cov-report=html

# Проверка линтерами
flake8 src/ --max-line-length=119
isort src/ --check-only
mypy src/ --ignore-missing-imports
```

## Результаты
- 62 теста - все проходят
- 100% покрытие reports.py
- Линтеры пройдены: flake8, isort, mypy

## Пример использования

```
from src.reports import spending_by_weekday
import pandas as pd

data = pd.DataFrame({
    'date': ['2024-10-01'],
    'amount': [100]
})
result = spending_by_weekday(data, date='2024-12-01')
print(result)
```

## Автор
[Наталья Шахтарина] - курсовой проект.