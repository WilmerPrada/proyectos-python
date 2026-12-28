"""Aurora Language Academy - a fictional Flask practice website.

Original demo project by Wilmer Prada. All people, courses and prices are
invented; enrollments are kept only in memory while the server runs.
"""

import secrets
from datetime import date

from flask import Flask, abort, redirect, render_template, request, url_for

app = Flask(__name__)

COURSES = [
    {
        "slug": "english-conversation",
        "language": "english",
        "language_en": "English",
        "language_es": "Inglés",
        "title_en": "English Conversation Club",
        "title_es": "Club de conversación en inglés",
        "level_en": "Intermediate · B1-B2",
        "level_es": "Intermedio · B1-B2",
        "summary_en": "Speak from day one with guided debates, role plays and real-life scenarios.",
        "summary_es": "Habla desde el primer día con debates guiados, simulaciones y situaciones reales.",
        "schedule_en": "Tue & Thu · 18:30-20:00",
        "schedule_es": "Mar y jue · 18:30-20:00",
        "weeks": 10,
        "price": 189,
        "icon": "💬",
        "accent": "violet",
    },
    {
        "slug": "english-for-work",
        "language": "english",
        "language_en": "English",
        "language_es": "Inglés",
        "title_en": "English for Work",
        "title_es": "Inglés para el trabajo",
        "level_en": "Upper intermediate · B2-C1",
        "level_es": "Intermedio alto · B2-C1",
        "summary_en": "Meetings, presentations and interviews with the vocabulary professionals actually use.",
        "summary_es": "Reuniones, presentaciones y entrevistas con el vocabulario que se usa de verdad.",
        "schedule_en": "Mon & Wed · 19:00-20:30",
        "schedule_es": "Lun y mié · 19:00-20:30",
        "weeks": 8,
        "price": 219,
        "icon": "💼",
        "accent": "coral",
    },
    {
        "slug": "spanish-foundations",
        "language": "spanish",
        "language_en": "Spanish",
        "language_es": "Español",
        "title_en": "Spanish Foundations",
        "title_es": "Fundamentos de español",
        "level_en": "Beginner · A1-A2",
        "level_es": "Principiante · A1-A2",
        "summary_en": "Build a solid base: everyday phrases, clear grammar and lots of friendly practice.",
        "summary_es": "Crea una base sólida: frases cotidianas, gramática clara y mucha práctica.",
        "schedule_en": "Mon & Thu · 17:30-19:00",
        "schedule_es": "Lun y jue · 17:30-19:00",
        "weeks": 12,
        "price": 199,
        "icon": "🌞",
        "accent": "amber",
    },
    {
        "slug": "french-in-focus",
        "language": "french",
        "language_en": "French",
        "language_es": "Francés",
        "title_en": "French in Focus",
        "title_es": "Francés en foco",
        "level_en": "Beginner · A1",
        "level_es": "Principiante · A1",
        "summary_en": "Pronunciation-first French for travel, culture and confident first conversations.",
        "summary_es": "Francés centrado en la pronunciación para viajar y conversar con confianza.",
        "schedule_en": "Wed & Fri · 18:00-19:30",
        "schedule_es": "Mié y vie · 18:00-19:30",
        "weeks": 10,
        "price": 179,
        "icon": "🥐",
        "accent": "rose",
    },
    {
        "slug": "german-step-by-step",
        "language": "german",
        "language_en": "German",
        "language_es": "Alemán",
        "title_en": "German Step by Step",
        "title_es": "Alemán paso a paso",
        "level_en": "Elementary · A2",
        "level_es": "Elemental · A2",
        "summary_en": "Cases and word order finally make sense with visual maps and steady drills.",
        "summary_es": "Los casos y el orden de palabras por fin tienen sentido con mapas visuales.",
        "schedule_en": "Tue & Fri · 19:00-20:30",
        "schedule_es": "Mar y vie · 19:00-20:30",
        "weeks": 12,
        "price": 209,
        "icon": "🧭",
        "accent": "teal",
    },
    {
        "slug": "italian-through-culture",
        "language": "italian",
        "language_en": "Italian",
        "language_es": "Italiano",
        "title_en": "Italian Through Culture",
        "title_es": "Italiano a través de la cultura",
        "level_en": "Intermediate · B1",
        "level_es": "Intermedio · B1",
        "summary_en": "Cinema, food and stories become your textbook in this joyful intermediate course.",
        "summary_es": "El cine, la comida y las historias se convierten en tu libro de texto.",
        "schedule_en": "Saturday · 10:00-13:00",
        "schedule_es": "Sábado · 10:00-13:00",
        "weeks": 9,
        "price": 169,
        "icon": "🎬",
        "accent": "green",
    },
]

TEACHERS = [
    {
        "name": "Elena Marín",
        "role_en": "English · Conversation lead",
        "role_es": "Inglés · Responsable de conversación",
        "bio_en": "Turns shy speakers into storytellers with humour and structure.",
        "bio_es": "Convierte a estudiantes tímidos en narradores con humor y estructura.",
        "initials": "EM",
    },
    {
        "name": "Lucas Fabre",
        "role_en": "French · Pronunciation coach",
        "role_es": "Francés · Entrenador de pronunciación",
        "bio_en": "Believes a good accent is a skill anyone can train, one sound at a time.",
        "bio_es": "Cree que un buen acento se entrena, sonido a sonido.",
        "initials": "LF",
    },
    {
        "name": "Greta Hoffmann",
        "role_en": "German · Grammar architect",
        "role_es": "Alemán · Arquitecta de la gramática",
        "bio_en": "Draws German grammar as maps so learners never feel lost.",
        "bio_es": "Dibuja la gramática alemana como mapas para que nadie se pierda.",
        "initials": "GH",
    },
    {
        "name": "Sofía Ricci",
        "role_en": "Italian & Spanish · Culture guide",
        "role_es": "Italiano y español · Guía cultural",
        "bio_en": "Teaches through film scenes, recipes and neighbourhood walks.",
        "bio_es": "Enseña con escenas de cine, recetas y paseos por el barrio.",
        "initials": "SR",
    },
]

ENROLLMENTS = []


@app.context_processor
def inject_globals():
    return {"year": date.today().year}


@app.route("/")
def home():
    return render_template("index.html", featured=COURSES[:3], teachers=TEACHERS[:2])


@app.route("/courses")
def courses():
    return render_template("courses.html", courses=COURSES)


@app.route("/courses/<slug>")
def course_detail(slug):
    course = next((c for c in COURSES if c["slug"] == slug), None)
    if course is None:
        abort(404)
    others = [c for c in COURSES if c["slug"] != slug][:3]
    return render_template("course.html", course=course, others=others)


@app.route("/about")
def about():
    return render_template("about.html", teachers=TEACHERS)


@app.route("/enroll", methods=["GET", "POST"])
def enroll():
    selected = request.args.get("course", "")
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        course_slug = request.form.get("course", "")
        course = next((c for c in COURSES if c["slug"] == course_slug), None)
        if not name or "@" not in email or course is None:
            return render_template(
                "enroll.html", courses=COURSES, selected=course_slug, error=True
            ), 400
        code = "AUR-" + secrets.token_hex(2).upper()
        ENROLLMENTS.append({"name": name, "email": email, "course": course_slug, "code": code})
        return render_template(
            "enroll.html", courses=COURSES, selected=course_slug,
            confirmation={"name": name, "course": course, "code": code},
        )
    return render_template("enroll.html", courses=COURSES, selected=selected)


@app.route("/contact", methods=["GET", "POST"])
def contact():
    sent = False
    if request.method == "POST":
        if request.form.get("name", "").strip() and "@" in request.form.get("email", "") \
                and request.form.get("message", "").strip():
            sent = True
        else:
            return render_template("contact.html", error=True), 400
    return render_template("contact.html", sent=sent)


@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
