"""Модель прогноза месячных трат: MLPRegressor vs baseline (среднее)."""
import sys
import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

MODEL_FILE = "model.pkl"
LAGS = 3


def monthly_totals_from_csv(path="data.csv"):
    df = pd.read_csv(path, parse_dates=["date"])
    s = df.groupby(df["date"].dt.to_period("M"))["amount"].sum()
    return s  # индекс — Period('YYYY-MM')


def make_features(totals, months):
    """Признаки: 3 прошлых месяца относительно их среднего + месяц (sin/cos).
    Цель: сумма месяца / среднее за 3 прошлых месяца (так модель не зависит
    от общего уровня цен и тренда)."""
    X, y, base = [], [], []
    for i in range(LAGS, len(totals)):
        last3 = totals[i - LAGS:i]
        X.append(features_row(last3, months[i]))
        base.append(np.mean(last3))
        y.append(totals[i])
    return np.array(X), np.array(y), np.array(base)


def features_row(last3, month):
    last3 = np.asarray(last3, dtype=float)
    ang = 2 * np.pi * month / 12
    return list(last3 / last3.mean()) + [np.sin(ang), np.cos(ang)]


def train(csv_path="data.csv"):
    s = monthly_totals_from_csv(csv_path)
    totals = s.values
    months = [p.month for p in s.index]
    X, y, base = make_features(totals, months)
    ratio = y / base

    split = int(len(X) * 0.75)             # время важно -> без перемешивания
    X_tr, X_te = X[:split], X[split:]
    r_tr = ratio[:split]
    y_te, b_te = y[split:], base[split:]

    model = make_pipeline(
        StandardScaler(),
        MLPRegressor(hidden_layer_sizes=(8,), alpha=10.0, max_iter=5000,
                     random_state=42))
    model.fit(X_tr, r_tr)
    mae_model = mean_absolute_error(y_te, model.predict(X_te) * b_te)
    # baseline: среднее за 3 прошлых месяца
    mae_base = mean_absolute_error(y_te, b_te)

    model.fit(X, ratio)                    # финальное дообучение на всех данных
    joblib.dump({"model": model}, MODEL_FILE)
    print(f"MAE нейросети (MLP): {mae_model:,.0f} ₸")
    print(f"MAE baseline (среднее за 3 мес.): {mae_base:,.0f} ₸")
    return mae_model, mae_base


def predict_next_month(history, next_month):
    """history — суммы по последним завершённым месяцам (старые -> новые).
    Если данных меньше 3 месяцев — возвращаем среднее."""
    if len(history) < LAGS:
        return float(np.mean(history)) if len(history) else 0.0
    try:
        bundle = joblib.load(MODEL_FILE)
    except FileNotFoundError:
        return float(np.mean(history))
    x = np.array([features_row(history[-LAGS:], next_month)])
    pred = bundle["model"].predict(x)[0] * float(np.mean(history[-LAGS:]))
    return max(float(pred), 0.0)


if __name__ == "__main__":
    train(sys.argv[1] if len(sys.argv) > 1 else "data.csv")
