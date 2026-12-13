from itertools import count

from flask import Flask, abort, redirect, render_template, request, url_for

from battle import Character, Mage, duel

app = Flask(__name__)
heroes = [
    dict(id=1, name="Маг", kind="mage", strength=8, health=42, mana=10),
    dict(id=2, name="Воин", kind="warrior", strength=11, health=48, mana=0),
]
ids = count(3)


def find_hero(hero_id):
    for hero in heroes:
        if hero["id"] == hero_id:
            return hero
    abort(404)


def form_data():
    name = request.form.get("name", "").strip()
    kind = request.form.get("kind")
    if not 1 <= len(name) <= 60:
        raise ValueError("Введите имя длиной от 1 до 60 символов.")
    if kind not in ("mage", "warrior"):
        raise ValueError("Выберите класс героя.")

    data = dict(name=name, kind=kind, mana=0)
    for field, minimum, label in [("strength", 1, "Сила"), ("health", 1, "Здоровье"), ("mana", 0, "Мана")]:
        if field == "mana" and kind == "warrior":
            continue
        value = request.form.get(field, type=int)
        if value is None or not minimum <= value <= 999:
            raise ValueError(f"{label}: введите целое число от {minimum} до 999.")
        data[field] = value
    return data


@app.get("/")
def index():
    query = request.args.get("q", "").strip()
    matches = [hero for hero in heroes if query.casefold() in hero["name"].casefold()]
    return render_template("index.html", heroes=matches, query=query)


@app.route("/heroes/new", methods=["GET", "POST"])
def create():
    if request.method == "POST":
        try:
            hero = form_data()
        except ValueError as error:
            return render_template("create.html", hero=request.form, error=error), 400
        hero["id"] = next(ids)
        heroes.append(hero)
        return redirect(url_for("detail", hero_id=hero["id"]))
    return render_template("create.html", hero={"kind": "warrior", "mana": 0})


@app.get("/heroes/<int:hero_id>")
def detail(hero_id):
    return render_template("detail.html", hero=find_hero(hero_id),
                           opponents=[hero for hero in heroes if hero["id"] != hero_id])


@app.route("/heroes/<int:hero_id>/edit", methods=["GET", "POST"])
def edit(hero_id):
    hero = find_hero(hero_id)
    if request.method == "POST":
        try:
            hero.update(form_data())
        except ValueError as error:
            return render_template("edit.html", hero=request.form, error=error), 400
        return redirect(url_for("detail", hero_id=hero_id))
    return render_template("edit.html", hero=hero)


@app.post("/heroes/<int:hero_id>/delete")
def delete(hero_id):
    heroes.remove(find_hero(hero_id))
    return redirect(url_for("index"))


def fighter(hero):
    stats = (hero["name"], hero["strength"], hero["health"])
    return Mage(*stats, hero["mana"]) if hero["kind"] == "mage" else Character(*stats)


@app.post("/heroes/<int:hero_id>/duel")
def fight(hero_id):
    hero = find_hero(hero_id)
    opponent = find_hero(request.form.get("opponent", type=int))
    if hero_id == opponent["id"]:
        abort(400)
    moves, winner = duel(fighter(hero), fighter(opponent))
    return render_template("duel.html", moves=moves, winner=winner)


if __name__ == "__main__":
    app.run()

