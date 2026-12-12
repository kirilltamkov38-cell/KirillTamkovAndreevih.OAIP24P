from flask import Flask, render_template, request, redirect, session
import random

app = Flask(__name__)
app.secret_key = "super-secret-key"

movies = [
    {"id": 1, "title": "Интерстеллар", "year": 2014, "genre": "Фантастика", "rating": 8.9},
    {"id": 2, "title": "Матрица", "year": 1999, "genre": "Фантастика", "rating": 8.8},
    {"id": 3, "title": "Шрек", "year": 2001, "genre": "Комедия", "rating": 9.9},
    {"id": 4, "title": "Джентльмены", "year": 2019, "genre": "Комедия", "rating": 9.2}
]

applications = []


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

    applications.append({
        "name": name,
        "age": age,
        "direction": direction,
        "goal": goal
    })

    return render_template(
        "result.html",
        name=name,
        age=age,
        direction=direction,
        goal=goal
    )


@app.route("/applications")
def show_applications():
    return render_template("applications.html", applications=applications)


if __name__ == "__main__":
    app.run(debug=True)
