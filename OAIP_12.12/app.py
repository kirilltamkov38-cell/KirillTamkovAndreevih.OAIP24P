from flask import Flask, render_template, redirect, session, request
import random
import sqlite3

app = Flask(__name__)
app.secret_key = "super-secret-key"

movies = [
    {"id": 1, "title": "Ужасающий", "year": 2016, "genre": "Ужасы", "rating": 8.9},
    {"id": 2, "title": "DBD in Movie", "year": 2027, "genre": "Ужасы", "rating": 8.8},
    {"id": 3, "title": "Пила: Игра на выживание", "year": 2001, "Триллер": "Комедия", "rating": 9.9},
    {"id": 4, "title": "Третий лишний", "year": 2012, "genre": "Комедия", "rating": 9.2}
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

    return render_template("favorites.html", movies=favorite_movies)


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
        return render_template(
            "index.html",
            movies=movies,
            favorites=favorites,
            favorites_count=len(favorites),
            error="Введите имя."
        )

    if len(goal) < 5:
        return render_template(
            "index.html",
            movies=movies,
            favorites=favorites,
            favorites_count=len(favorites),
            error="Цель должна содержать минимум 5 символов."
        )

    try:
        age = int(age_text)
    except ValueError:
        return render_template(
            "index.html",
            movies=movies,
            favorites=favorites,
            favorites_count=len(favorites),
            error="Возраст должен быть числом."
        )

    if age < 14 or age > 100:
        return render_template(
            "index.html",
            movies=movies,
            favorites=favorites,
            favorites_count=len(favorites),
            error="Возраст должен быть от 14 до 100 лет."
        )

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

    cursor.execute("SELECT COUNT(*) FROM applications")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(age) FROM applications")
    avg_age = cursor.fetchone()[0]
    avg_age = round(avg_age) if avg_age is not None else 0

    conn.close()

    return render_template(
        "applications.html",
        applications=applications,
        total=total,
        avg_age=avg_age
    )


if __name__ == "__main__":
    init_db()
    app.run(debug=True)