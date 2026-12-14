from flask import Flask, flash, render_template, redirect, request
import sqlite3

app = Flask(__name__)
app.secret_key = "it-club-change-this-key"

DIRECTIONS = [
    "Python-разработка",
    "Веб-разработка",
    "Робототехника",
    "Кибербезопасность",
    "Графический дизайн",
]

DEMO_APPLICATIONS = [
    ("Алина Ковалёва", 15, "Python-разработка", "Хочу собрать телеграм-бота для учёбы"),
    ("Марк Соколов", 17, "Кибербезопасность", "Планирую участвовать в CTF-соревнованиях"),
    ("Ева Лебедева", 14, "Робототехника", "Хочу собрать первого автономного робота"),
]


def init_db():
    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            direction TEXT NOT NULL,
            goal TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def seed_demo_data():
    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM applications")
    count = cursor.fetchone()[0]

    if count == 0:
        cursor.executemany(
            "INSERT INTO applications (name, age, direction, goal) VALUES (?, ?, ?, ?)",
            DEMO_APPLICATIONS
        )
        conn.commit()

    conn.close()


def render_index(error=None):
    return render_template(
        "index.html",
        directions=DIRECTIONS,
        error=error
    )


@app.route("/")
def index():
    return render_index()


@app.route("/result", methods=["POST"])
def result():
    name = request.form.get("username", "").strip()
    age_text = request.form.get("age", "").strip()
    direction = request.form.get("direction", "").strip()
    goal = request.form.get("goal", "").strip()

    if len(name) < 2:
        return render_index("Введите имя: минимум 2 символа.")

    if direction not in DIRECTIONS:
        return render_index("Выберите направление из списка.")

    if len(goal) < 8:
        return render_index("Цель должна содержать минимум 8 символов.")

    try:
        age = int(age_text)
    except ValueError:
        return render_index("Возраст должен быть числом.")

    if age < 12 or age > 85:
        return render_index("Возраст должен быть от 12 до 85 лет.")

    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO applications (name, age, direction, goal) VALUES (?, ?, ?, ?)",
        (name, age, direction, goal)
    )
    conn.commit()
    conn.close()

    return render_template(
        "result.html",
        name=name,
        age=age,
        direction=direction,
        goal=goal
    )


@app.route("/applications")
def show_applications():
    conn = sqlite3.connect("applications.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM applications ORDER BY id DESC")
    applications = cursor.fetchall()
    conn.close()

    total = len(applications)

    return render_template(
        "applications.html",
        applications=applications,
        total=total
    )


@app.route("/delete/<int:application_id>", methods=["POST"])
def delete_application(application_id):
    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM applications WHERE id = ?",
        (application_id,)
    )

    conn.commit()
    conn.close()

    flash("Заявка успешно удалена!")
    return redirect("/applications")


if __name__ == "__main__":
    init_db()
    seed_demo_data()
    app.run(debug=True)