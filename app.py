import sqlite3
from datetime import date
from flask import Flask, render_template, request, redirect, url_for, flash
import pandas as pd
from model import predict_next_month

DB = "expenses.db"
CATEGORIES = ["Еда", "Транспорт", "Учёба", "Развлечения", "Связь"]

app = Flask(__name__)
app.secret_key = "change-me"


def get_conn():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            comment TEXT)""")
        empty = conn.execute("SELECT COUNT(*) FROM expenses").fetchone()[0] == 0
    if empty:                       # первый запуск: загружаем учебные данные
        try:
            df = pd.read_csv("data.csv")
            with get_conn() as conn:
                df[["amount", "category", "date", "comment"]].fillna("").to_sql(
                    "expenses", conn, if_exists="append", index=False)
        except FileNotFoundError:
            pass


def validate(amount_raw, category, date_raw):
    errors = []
    try:
        amount = float(str(amount_raw).replace(",", "."))
        if amount <= 0:
            errors.append("Сумма должна быть больше нуля.")
    except ValueError:
        amount = None
        errors.append("Сумма должна быть числом.")
    if not category or not category.strip():
        errors.append("Категория не может быть пустой.")
    try:
        date.fromisoformat(date_raw)
    except (ValueError, TypeError):
        errors.append("Некорректная дата.")
    return amount, errors


def forecast():
    """Прогноз на следующий месяц после последнего завершённого."""
    cur = date.today().strftime("%Y-%m")
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT substr(date,1,7) ym, SUM(amount) s FROM expenses "
            "WHERE substr(date,1,7) < ? GROUP BY ym ORDER BY ym", (cur,)
        ).fetchall()
    if not rows:
        return None, None
    history = [r["s"] for r in rows]
    last = pd.Period(rows[-1]["ym"]) + 1
    return predict_next_month(history, last.month), str(last)


@app.route("/")
def index():
    with get_conn() as conn:
        total = conn.execute("SELECT COALESCE(SUM(amount),0) FROM expenses").fetchone()[0]
        cats = conn.execute(
            "SELECT category, SUM(amount) s, AVG(amount) a FROM expenses "
            "GROUP BY category ORDER BY s DESC").fetchall()
        last = conn.execute(
            "SELECT * FROM expenses ORDER BY date DESC, id DESC LIMIT 15").fetchall()
    breakdown = [{"category": c["category"], "sum": c["s"], "avg": c["a"],
                  "pct": (c["s"] / total * 100) if total else 0} for c in cats]
    pred, pred_month = forecast()
    return render_template("index.html", total=total, breakdown=breakdown,
                           last=last, pred=pred, pred_month=pred_month,
                           categories=CATEGORIES, today=date.today().isoformat())


@app.route("/add", methods=["POST"])
def add():
    amount, errors = validate(request.form.get("amount"),
                              request.form.get("category"),
                              request.form.get("date"))
    if errors:
        for e in errors:
            flash(e)
    else:
        with get_conn() as conn:
            conn.execute(
                "INSERT INTO expenses (amount, category, date, comment) VALUES (?,?,?,?)",
                (amount, request.form["category"].strip(),
                 request.form["date"], request.form.get("comment", "").strip()))
        flash("Трата добавлена!")
    return redirect(url_for("index"))


init_db()

if __name__ == "__main__":
    app.run(debug=True)
