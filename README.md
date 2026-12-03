# Умный анализатор расходов с прогнозом

Flask + SQLite + scikit-learn (MLPRegressor). Добавляйте траты, смотрите
статистику по категориям и прогноз расходов на следующий месяц.

## Запуск локально
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python generate_data.py   # учебные данные -> data.csv
python model.py           # обучение -> model.pkl, выводит MAE
python app.py             # http://127.0.0.1:5000
```

## Docker
```bash
docker build -t expenses . && docker run -p 8000:8000 expenses
```

## Деплой на Render
New → Web Service → репозиторий GitHub.
Build: `pip install -r requirements.txt && python generate_data.py && python model.py`
Start: `gunicorn app:app`

## Структура
- `app.py` — Flask, маршруты, валидация, SQLite
- `model.py` — обучение и `predict_next_month()`
- `generate_data.py` — генерация датасета (24 мес., 5 категорий)
- `templates/index.html` — интерфейс (Bootstrap)
- `test_app.py` — 5 тестовых сценариев

## Модель
Признаки: суммы за 3 предыдущих месяца (относительно их среднего) + месяц
года (sin/cos). Цель — отношение суммы месяца к среднему за 3 месяца.
Сравнение с baseline (среднее за 3 месяца) по MAE на отложенной выборке —
в выводе `python model.py`.
