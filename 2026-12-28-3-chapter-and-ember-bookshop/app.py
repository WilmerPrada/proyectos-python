"""Chapter & Ember — a fictional independent bookshop.

A complete practice website built with Flask, Jinja2 and Bootstrap 5.
All content is original and fictional. Data lives in memory: a catalogue
of invented books and a small events programme. Pages are in English by
default and can be translated to Spanish with the ES/EN button.
"""

import secrets
from datetime import date

from flask import Flask, abort, redirect, render_template, request, url_for

app = Flask(__name__)

# ---------------------------------------------------------------------------
# In-memory catalogue (fictional books, authors and events)
# ---------------------------------------------------------------------------

GENRES = {
    "fiction": {"en": "Fiction", "es": "Ficción", "icon": "📖"},
    "mystery": {"en": "Mystery", "es": "Misterio", "icon": "🔎"},
    "fantasy": {"en": "Fantasy", "es": "Fantasía", "icon": "🐉"},
    "poetry": {"en": "Poetry", "es": "Poesía", "icon": "🪶"},
    "history": {"en": "History", "es": "Historia", "icon": "🏛️"},
    "children": {"en": "Children", "es": "Infantil", "icon": "🧸"},
}

BOOKS = [
    {
        "slug": "the-cartographers-daughter",
        "title": "The Cartographer's Daughter",
        "author": "Elena Marwick",
        "genre": "fiction",
        "price": 18.90,
        "pages": 342,
        "year": 2025,
        "rating": 4.8,
        "stock": 14,
        "cover": "cover-burgundy",
        "badge_en": "Staff pick",
        "badge_es": "Recomendado",
        "desc_en": "A young mapmaker inherits an atlas whose coastlines redraw themselves each night, and follows them towards the mother she never knew.",
        "desc_es": "Una joven cartógrafa hereda un atlas cuyas costas se redibujan cada noche y las sigue en busca de la madre que nunca conoció.",
    },
    {
        "slug": "a-study-in-ember",
        "title": "A Study in Ember",
        "author": "Tomas Rye",
        "genre": "mystery",
        "price": 16.50,
        "pages": 288,
        "year": 2024,
        "rating": 4.6,
        "stock": 9,
        "cover": "cover-ink",
        "badge_en": "Bestseller",
        "badge_es": "Más vendido",
        "desc_en": "When the old lighthouse keeper vanishes, a retired inspector must read the ashes of a burned logbook before the tide erases the truth.",
        "desc_es": "Cuando desaparece el viejo farero, una inspectora retirada debe leer las cenizas de un diario quemado antes de que la marea borre la verdad.",
    },
    {
        "slug": "the-ninth-garden",
        "title": "The Ninth Garden",
        "author": "Priya Solace",
        "genre": "fantasy",
        "price": 21.00,
        "pages": 512,
        "year": 2025,
        "rating": 4.9,
        "stock": 11,
        "cover": "cover-forest",
        "badge_en": "New arrival",
        "badge_es": "Novedad",
        "desc_en": "Eight gardens guard the seasons of a floating city. The ninth was sealed a century ago — and something inside has started to bloom.",
        "desc_es": "Ocho jardines guardan las estaciones de una ciudad flotante. El noveno se selló hace un siglo, y algo en su interior ha empezado a florecer.",
    },
    {
        "slug": "letters-from-a-small-harbour",
        "title": "Letters from a Small Harbour",
        "author": "June Okafor",
        "genre": "poetry",
        "price": 12.90,
        "pages": 96,
        "year": 2023,
        "rating": 4.7,
        "stock": 20,
        "cover": "cover-sea",
        "badge_en": "",
        "badge_es": "",
        "desc_en": "Sixty poems written over one winter by the sea: gulls, ferry timetables, salt on the windows and the people who stay.",
        "desc_es": "Sesenta poemas escritos durante un invierno junto al mar: gaviotas, horarios de ferry, sal en las ventanas y la gente que se queda.",
    },
    {
        "slug": "empires-of-salt-and-silk",
        "title": "Empires of Salt and Silk",
        "author": "Marcus Feld",
        "genre": "history",
        "price": 27.50,
        "pages": 624,
        "year": 2024,
        "rating": 4.5,
        "stock": 6,
        "cover": "cover-brass",
        "badge_en": "",
        "badge_es": "",
        "desc_en": "How two humble goods — salt and silk — financed fleets, toppled dynasties and quietly redrew the map of the medieval world.",
        "desc_es": "Cómo dos productos humildes, la sal y la seda, financiaron flotas, derribaron dinastías y redibujaron en silencio el mapa del mundo medieval.",
    },
    {
        "slug": "pip-and-the-moon-train",
        "title": "Pip and the Moon Train",
        "author": "Ada Lindqvist",
        "genre": "children",
        "price": 11.90,
        "pages": 64,
        "year": 2025,
        "rating": 4.9,
        "stock": 25,
        "cover": "cover-plum",
        "badge_en": "Family favourite",
        "badge_es": "Favorito familiar",
        "desc_en": "Every full moon, a silver train stops at Pip's garden gate. Tonight, the conductor has lost the last star — and Pip must help find it.",
        "desc_es": "Cada luna llena, un tren plateado se detiene en la puerta del jardín de Pip. Esta noche, el maquinista ha perdido la última estrella y Pip debe ayudar a encontrarla.",
    },
    {
        "slug": "the-quiet-hours",
        "title": "The Quiet Hours",
        "author": "Rosa Delacroix",
        "genre": "fiction",
        "price": 17.90,
        "pages": 304,
        "year": 2024,
        "rating": 4.4,
        "stock": 8,
        "cover": "cover-sage",
        "badge_en": "",
        "badge_es": "",
        "desc_en": "Three night-shift workers — a baker, a nurse and a radio host — share one city, one winter and a secret none of them can keep alone.",
        "desc_es": "Tres trabajadores del turno de noche —una panadera, una enfermera y un locutor— comparten una ciudad, un invierno y un secreto que ninguno puede guardar solo.",
    },
    {
        "slug": "the-alchemists-ledger",
        "title": "The Alchemist's Ledger",
        "author": "Henrik Voss",
        "genre": "mystery",
        "price": 19.90,
        "pages": 416,
        "year": 2023,
        "rating": 4.6,
        "stock": 5,
        "cover": "cover-ember",
        "badge_en": "",
        "badge_es": "",
        "desc_en": "A rare-books dealer finds a ledger that records debts no one remembers owing — each one payable in a memory instead of gold.",
        "desc_es": "Un librero de libros raros encuentra un libro de cuentas con deudas que nadie recuerda haber contraído, pagaderas con recuerdos en lugar de oro.",
    },
    {
        "slug": "where-the-river-remembers",
        "title": "Where the River Remembers",
        "author": "Sofia Andrada",
        "genre": "fantasy",
        "price": 20.50,
        "pages": 448,
        "year": 2025,
        "rating": 4.8,
        "stock": 12,
        "cover": "cover-river",
        "badge_en": "Staff pick",
        "badge_es": "Recomendado",
        "desc_en": "The river keeps every story ever told on its banks. When the stories begin to change, a ferryman's apprentice must row upstream to find out why.",
        "desc_es": "El río guarda todas las historias contadas en sus orillas. Cuando las historias empiezan a cambiar, la aprendiz de un barquero debe remar río arriba para descubrir por qué.",
    },
]

EVENTS = [
    {
        "icon": "🕯️",
        "title_en": "Candlelit Poetry Night",
        "title_es": "Noche de poesía a la luz de las velas",
        "when_en": "First Friday of every month · 19:30",
        "when_es": "Primer viernes de cada mes · 19:30",
        "desc_en": "Open mic among the shelves. Bring a poem of your own or read a favourite; hot chocolate is on the house.",
        "desc_es": "Micrófono abierto entre las estanterías. Trae un poema tuyo o lee uno favorito; el chocolate caliente invita la casa.",
    },
    {
        "icon": "📚",
        "title_en": "The Slow Readers' Club",
        "title_es": "Club de lectores sin prisa",
        "when_en": "Every Wednesday · 18:00",
        "when_es": "Cada miércoles · 18:00",
        "desc_en": "One chapter a week, discussed over tea. No homework, no spoilers — just good company and a great book.",
        "desc_es": "Un capítulo por semana, comentado con té. Sin deberes ni spoilers: solo buena compañía y un gran libro.",
    },
    {
        "icon": "🧒",
        "title_en": "Saturday Story Corner",
        "title_es": "Rincón de cuentos del sábado",
        "when_en": "Every Saturday · 11:00",
        "when_es": "Cada sábado · 11:00",
        "desc_en": "Picture-book readings and drawing for children aged 3 to 8, with a cosy rug and plenty of cushions.",
        "desc_es": "Lecturas de cuentos ilustrados y dibujo para niños de 3 a 8 años, con alfombra acogedora y muchos cojines.",
    },
    {
        "icon": "✍️",
        "title_en": "Meet the Author Evenings",
        "title_es": "Encuentros con autores",
        "when_en": "Monthly · dates on the noticeboard",
        "when_es": "Mensual · fechas en el tablón",
        "desc_en": "Local and visiting writers talk about their new books, answer questions and sign copies in the reading room.",
        "desc_es": "Escritores locales y de visita hablan de sus nuevos libros, responden preguntas y firman ejemplares en la sala de lectura.",
    },
]

RESERVATIONS = []  # in-memory demo storage


def find_book(slug):
    for book in BOOKS:
        if book["slug"] == slug:
            return book
    return None


@app.context_processor
def inject_globals():
    return {"year": date.today().year, "genres": GENRES}


@app.route("/")
def index():
    featured = [b for b in BOOKS if b["badge_en"]][:3]
    stats = {
        "titles": 12400,
        "events": 96,
        "readers": 3800,
        "years": 18,
    }
    return render_template("index.html", featured=featured, events=EVENTS[:3], stats=stats)


@app.route("/catalogue")
def catalogue():
    genre = request.args.get("genre", "").strip()
    query = request.args.get("q", "").strip().lower()
    books = BOOKS
    if genre in GENRES:
        books = [b for b in books if b["genre"] == genre]
    if query:
        books = [
            b for b in books
            if query in b["title"].lower() or query in b["author"].lower()
        ]
    return render_template(
        "catalogue.html", books=books, active_genre=genre, query=query
    )


@app.route("/book/<slug>")
def book_detail(slug):
    book = find_book(slug)
    if book is None:
        abort(404)
    related = [b for b in BOOKS if b["genre"] == book["genre"] and b["slug"] != slug][:3]
    if len(related) < 3:
        related += [b for b in BOOKS if b not in related and b["slug"] != slug][: 3 - len(related)]
    return render_template("book.html", book=book, related=related)


@app.route("/events")
def events():
    return render_template("events.html", events=EVENTS)


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/reserve", methods=["GET", "POST"])
def reserve():
    preselected = request.args.get("book", "")
    errors = {}
    values = {"name": "", "email": "", "book": preselected, "copies": "1", "note": ""}
    if request.method == "POST":
        for key in values:
            values[key] = request.form.get(key, "").strip()
        if len(values["name"]) < 2:
            errors["name"] = True
        if "@" not in values["email"] or "." not in values["email"].split("@")[-1]:
            errors["email"] = True
        book = find_book(values["book"])
        if book is None:
            errors["book"] = True
        try:
            copies = int(values["copies"])
            if copies < 1 or copies > 5:
                errors["copies"] = True
        except ValueError:
            copies = 1
            errors["copies"] = True
        if not errors:
            code = "CE-" + secrets.token_hex(3).upper()
            RESERVATIONS.append(
                {"code": code, "name": values["name"], "book": book["title"], "copies": copies}
            )
            return redirect(url_for("reserved", code=code))
    return render_template(
        "reserve.html", books=BOOKS, errors=errors, values=values
    )


@app.route("/reserved/<code>")
def reserved(code):
    reservation = next((r for r in RESERVATIONS if r["code"] == code), None)
    if reservation is None:
        abort(404)
    return render_template("reserved.html", reservation=reservation)


@app.route("/contact", methods=["GET", "POST"])
def contact():
    sent = False
    errors = {}
    values = {"name": "", "email": "", "message": ""}
    if request.method == "POST":
        for key in values:
            values[key] = request.form.get(key, "").strip()
        if len(values["name"]) < 2:
            errors["name"] = True
        if "@" not in values["email"] or "." not in values["email"].split("@")[-1]:
            errors["email"] = True
        if len(values["message"]) < 10:
            errors["message"] = True
        sent = not errors
    return render_template("contact.html", sent=sent, errors=errors, values=values)


@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
