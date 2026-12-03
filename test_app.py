"""Запуск: python test_app.py  — 5 сценариев тестирования."""
import os
import app as A

A.DB = "test.db"
if os.path.exists(A.DB):
    os.remove(A.DB)
A.init_db()
c = A.app.test_client()


def count():
    with A.get_conn() as conn:
        return conn.execute("SELECT COUNT(*) FROM expenses").fetchone()[0]


n0 = count()
c.post("/add", data={"amount": "1500", "category": "Еда", "date": "2026-01-10"})
assert count() == n0 + 1, "1: добавление траты"
c.post("/add", data={"amount": "-5", "category": "Еда", "date": "2026-01-10"})
assert count() == n0 + 1, "2: отрицательная сумма отклонена"
c.post("/add", data={"amount": "100", "category": "", "date": "2026-01-10"})
assert count() == n0 + 1, "3: пустая категория отклонена"
c.post("/add", data={"amount": "abc", "category": "Еда", "date": "2026-01-10"})
assert count() == n0 + 1, "4: нечисловая сумма отклонена"
r = c.get("/")
assert r.status_code == 200 and "Прогноз" in r.get_data(as_text=True), "5: страница и прогноз"
print("Все 5 сценариев пройдены ✅")
os.remove(A.DB)
