from flask import Flask, flash, render_template, redirect, session, request, url_for
import random
import sqlite3

app = Flask(__name__)
app.secret_key = "change-this-key"

movies = [
    {
        "id": 1,
        "title": "Побег из Шоушенка",
        "year": 1994,
        "genre": "Драма",
        "rating": 9.5
    },
    {
        "id": 2,
        "title": "Криминальное чтиво",
        "year": 1994,
        "genre": "Триллер",
        "rating": 8.9
    },
    {
        "id": 3,
        "title": "Начало",
        "year": 2010,
        "genre": "Боевик",
        "rating": 8.8
    },
    {
        "id": 4,
        "title": "Зелёная миля",
        "year": 1999,
        "genre": "Драма",
        "rating": 9.1
    }
]

applications = []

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
Ф
@app.route("/")
def index():
    favorites = session.get("favorites", [])
    return render_template(
        "index.html",
        movies=movies,
        favorites=favorites,
        favorites_count=len(favorites)
    )

@app.route("/add/<int:movie_id>")
def add_favorite(movie_id):
    if "favorites" not in session:
        session["favorites"] = []
    favorites = session["favorites"]
    if movie_id not in favorites:
        favorites.append(movie_id)
    session["favorites"] = favorites
    return redirect("/")

@app.route("/favorites")
def favorites():
    favorite_ids = session.get("favorites", [])
    favorite_movies = []
    for movie in movies:
        if movie["id"] in favorite_ids:
            favorite_movies.append(movie)
    return render_template(
        "favorites.html",
        movies=favorite_movies
    )

@app.route("/remove/<int:movie_id>")
def remove_favorite(movie_id):
    favorites = session.get("favorites", [])
    if movie_id in favorites:
        favorites.remove(movie_id)
    session["favorites"] = favorites
    return redirect("/favorites")

@app.route("/clear")
def clear_favorites():
    session["favorites"] = []
    return redirect("/favorites")

@app.route("/random")
def randomindex():
    movie = random.choice(movies)
    return render_template("random.html", movie=movie)

@app.route("/result", methods=["POST"])
def result():
    name = request.form["username"].strip()
    age_text = request.form["age"]
    direction = request.form["direction"]
    goal = request.form["goal"].strip()

    favorites = session.get("favorites", [])

    if not name:
        return render_template("index.html",
                               movies=movies, favorites=favorites, favorites_count=len(favorites),
                               error="Введите имя.")

    if len(goal) < 5:
        return render_template("index.html",
                               movies=movies, favorites=favorites, favorites_count=len(favorites),
                               error="Цель должна содержать минимум 5 символов.")

    try:
        age = int(age_text)
    except ValueError:
        return render_template("index.html",
                               movies=movies, favorites=favorites, favorites_count=len(favorites),
                               error="Возраст должен быть числом.")

    if age < 14 or age > 100:
        return render_template("index.html",
                               movies=movies, favorites=favorites, favorites_count=len(favorites),
                               error="Возраст должен быть от 14 до 100 лет.")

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

# --- ОБНОВЛЕННЫЙ МАРШРУТ ПОИСКА И ФИЛЬТРАЦИИ ---
@app.route("/applications")
def show_applications():
    search = request.args.get("search", "").strip()
    direction = request.args.get("direction", "")
    age_filter = request.args.get("age", "")      # Дополнительное задание
    sort = request.args.get("sort", "new")        # Дополнительное задание

    conn = sqlite3.connect("applications.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    sql = "SELECT * FROM applications WHERE 1=1"
    params = []

    if search:
        sql += " AND name LIKE ?"
        params.append(f"%{search}%")

    if direction:
        sql += " AND direction = ?"
        params.append(direction)

    # Дополнительное задание: фильтр по возрасту
    if age_filter == "under18":
        sql += " AND age < 18"
    elif age_filter == "18plus":
        sql += " AND age >= 18"

    # Дополнительное задание: сортировка
    if sort == "old":
        sql += " ORDER BY id ASC"
    else:
        sql += " ORDER BY id DESC"

    cursor.execute(sql, params)
    applications = cursor.fetchall()
    conn.close()

    total = len(applications)
    return render_template(
        "applications.html",
        applications=applications,
        search=search,
        direction=direction,
        age_filter=age_filter,
        sort=sort,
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

@app.route("/edit/<int:application_id>", methods=["GET", "POST"])
def edit_application(application_id):
    conn = sqlite3.connect("applications.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM applications WHERE id = ?", (application_id,))
    application = cursor.fetchone()

    if application is None:
        conn.close()
        return "Заявка не найдена", 404

    if request.method == "POST":
        name = request.form["username"].strip()
        age = int(request.form["age"])
        direction = request.form["direction"]
        goal = request.form["goal"].strip()

        errors = []
        if not name:
            errors.append("Имя не может быть пустым!")
        if not (14 <= age <= 100):
            errors.append("Возраст должен быть от 14 до 100 лет")
        if len(goal) < 5:
            errors.append("Цель должна быть не короче 5 символов")

        if errors:
            for error in errors:
                flash(error, "error")
            conn.close()
            return render_template("edit.html", application=application)

        cursor.execute(
            """UPDATE applications
               SET name = ?, age = ?, direction = ?, goal = ?
               WHERE id = ?""",
            (name, age, direction, goal, application_id)
        )
        conn.commit()
        conn.close()

        flash("Заявка успешно обновлена!", "success")
        return redirect("/applications")

    conn.close()
    return render_template("edit.html", application=application)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)