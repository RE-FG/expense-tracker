"""Генерация учебного набора данных: 24 месяца трат по 5 категориям -> data.csv"""
import calendar
from datetime import date
import numpy as np
import pandas as pd

CATEGORIES = ["Еда", "Транспорт", "Учёба", "Развлечения", "Связь"]


def build_csv(path="data.csv", months=24, seed=42):
    rng = np.random.default_rng(seed)
    today = date.today()
    recs = []
    for i in range(months, 0, -1):
        mm = today.month - i
        yy = today.year + (mm - 1) // 12
        mm = (mm - 1) % 12 + 1
        days = calendar.monthrange(yy, mm)[1]
        g = 1.015 ** (months - i)          # рост цен ~1.5% в месяц
        fun = 1.5 if mm in (12, 7, 8) else 1.0
        edu = 2.0 if mm in (1, 9) else 1.0
        for d in range(1, days + 1):
            dt = date(yy, mm, d).isoformat()
            recs.append((dt, "Еда", round(float(max(800, rng.normal(2500, 600))) * g, 2), ""))
            if d % 2 == 0:
                recs.append((dt, "Транспорт", round(float(max(200, rng.normal(700, 150))) * g, 2), ""))
            if rng.random() < 0.15 * fun:
                recs.append((dt, "Развлечения", round(float(max(1000, rng.normal(5000, 1500)) * fun), 2), ""))
            if rng.random() < 0.06 * edu:
                recs.append((dt, "Учёба", round(float(max(1000, rng.normal(6000, 2000))), 2), ""))
        recs.append((date(yy, mm, 1).isoformat(), "Связь", 3000.0, "Тариф"))
    df = pd.DataFrame(recs, columns=["date", "category", "amount", "comment"])
    df.to_csv(path, index=False)
    return df


if __name__ == "__main__":
    df = build_csv()
    print(f"Сгенерировано {len(df)} записей -> data.csv")
