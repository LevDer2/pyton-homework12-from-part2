from flask import Flask, render_template, request, url_for, redirect, abort
from dotenv import load_dotenv
from functools import lru_cache
import requests
import random
import os

app = Flask(__name__)

load_dotenv()
TOKEN = os.getenv("TMDB_TOKEN")
TMDB_URL = "https://api.themoviedb.org/3/movie/popular"

registered_participants = []

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/countries")
def countries():
    return render_template("countries.html")


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form["name"]
        return render_template("contact.html", name=name)
    return render_template("contact.html")

@lru_cache(maxsize=1)
def get_movies():
    if not TOKEN:
        abort(503, description="TMDB API Key not found")
    headers = {
        "accept": "application/json"
    }
    params = {
        "api_key": TOKEN,
        "language": "uk-UA",
        "page": 1
    }
    try:
        response = requests.get(
            TMDB_URL,
            headers=headers,
            params=params,
            timeout=10
        )
        print("TMDB Status:", response.status_code)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as error:
        print("Error:", type(error).__name__)
        abort(502, description="Error connecting to TMDB")
    movies = data["results"][:10]
    if not movies:
        abort(503, description="List of films is empty")
    return dict(enumerate(movies, start=1))



@app.route("/movies")
def movies():
    return render_template(
        "movies.html",
        movies=get_movies()
    )


@app.route("/movie/<int:id>")
def movie(id):
    if id not in range(1, 11):
        abort(404)
    movies = get_movies()

    if id not in movies:
        abort(404)

    return render_template(
        "movie.html",
        movie=movies[id]
    )


@app.route("/random")
def random_movie():
    movies = get_movies()
    movie_id = random.choice(list(movies.keys()))
    return redirect(url_for("movie", id=movie_id))

@app.route("/event_register", methods=["GET", "POST"])
def event_register():

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        time = request.form.get("time", "")

        if not name or not email or not time:
            return render_template(
                "event_register.html",
                error="Заповніть усі поля!"
            )

        if time not in ["Ранок", "День", "Вечір"]:
            return render_template(
                "event_register.html",
                error="Виберіть правильний час участі!"
            )

        participant = {
            "name": name,
            "email": email,
            "time": time
        }
        registered_participants.append(participant)
        return redirect(url_for("participants"))
    return render_template("event_register.html")


@app.route("/participants")
def participants():
    return render_template(
        "participants.html",
        participants=registered_participants
    )

if __name__ == "__main__":
    app.run(debug=True)