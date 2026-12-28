"""
Northlight Dental Studio — a fictional dental clinic website.

Built with Python and Flask as a professional practice project:
server-side routing, in-memory data, a treatment catalogue with
category filtering, detail pages and an appointment form that
validates input and issues a confirmation code.

All content is fictional and original. No real patient data is stored;
appointments live only in memory while the server runs.
"""

from __future__ import annotations

import secrets
import string
from datetime import date

from flask import Flask, abort, redirect, render_template, request, url_for

app = Flask(__name__)

# ---------------------------------------------------------------------------
# In-memory data (fictional)
# ---------------------------------------------------------------------------

CATEGORIES = [
    {"slug": "preventive", "en": "Preventive", "es": "Preventiva"},
    {"slug": "restorative", "en": "Restorative", "es": "Restauradora"},
    {"slug": "aesthetic", "en": "Aesthetic", "es": "Estética"},
    {"slug": "orthodontics", "en": "Orthodontics", "es": "Ortodoncia"},
]

TREATMENTS = [
    {
        "slug": "check-up-and-cleaning",
        "category": "preventive",
        "icon": "🪥",
        "price": 45,
        "minutes": 45,
        "name_en": "Check-up & professional cleaning",
        "name_es": "Revisión y limpieza profesional",
        "short_en": "Full examination, digital X-ray review and a gentle polish to keep gums healthy.",
        "short_es": "Exploración completa, revisión de radiografías digitales y pulido suave para unas encías sanas.",
        "detail_en": "We examine teeth, gums and bite, review digital X-rays when needed, remove tartar with ultrasound and finish with a polish and personalised home-care advice.",
        "detail_es": "Examinamos dientes, encías y mordida, revisamos radiografías digitales si hace falta, retiramos el sarro con ultrasonidos y terminamos con pulido y consejos personalizados de cuidado en casa.",
        "steps_en": ["Examination and X-ray review", "Ultrasonic tartar removal", "Polish and fluoride finish"],
        "steps_es": ["Exploración y revisión de radiografías", "Retirada de sarro con ultrasonidos", "Pulido y acabado con flúor"],
    },
    {
        "slug": "composite-filling",
        "category": "restorative",
        "icon": "🦷",
        "price": 70,
        "minutes": 60,
        "name_en": "Tooth-coloured composite filling",
        "name_es": "Empaste de composite del color del diente",
        "short_en": "Discreet, metal-free repair of cavities that blends with your natural enamel.",
        "short_es": "Reparación discreta y sin metal de caries que se integra con tu esmalte natural.",
        "detail_en": "After removing the decay under local anaesthesia, we rebuild the tooth layer by layer with composite resin matched to your shade, then shape and polish the bite.",
        "detail_es": "Tras retirar la caries con anestesia local, reconstruimos el diente capa a capa con resina composite de tu tono y ajustamos y pulimos la mordida.",
        "steps_en": ["Local anaesthesia", "Decay removal and shade matching", "Layered rebuild and polish"],
        "steps_es": ["Anestesia local", "Retirada de caries y elección de tono", "Reconstrucción por capas y pulido"],
    },
    {
        "slug": "dental-implant",
        "category": "restorative",
        "icon": "⚓",
        "price": 890,
        "minutes": 90,
        "name_en": "Single dental implant",
        "name_es": "Implante dental unitario",
        "short_en": "A fixed, natural-feeling replacement for a missing tooth, planned in 3D.",
        "short_es": "Sustitución fija y natural de un diente ausente, planificada en 3D.",
        "detail_en": "A titanium implant acts as a new root. After a healing period we fit a custom ceramic crown designed digitally to match the neighbouring teeth in shape and colour.",
        "detail_es": "Un implante de titanio actúa como nueva raíz. Tras el periodo de cicatrización colocamos una corona cerámica a medida, diseñada digitalmente para igualar forma y color.",
        "steps_en": ["3D planning and study", "Implant placement", "Custom ceramic crown"],
        "steps_es": ["Planificación y estudio 3D", "Colocación del implante", "Corona cerámica a medida"],
    },
    {
        "slug": "teeth-whitening",
        "category": "aesthetic",
        "icon": "✨",
        "price": 180,
        "minutes": 75,
        "name_en": "Professional teeth whitening",
        "name_es": "Blanqueamiento dental profesional",
        "short_en": "A brighter smile in one session, with enamel-safe gel and LED activation.",
        "short_es": "Una sonrisa más luminosa en una sesión, con gel seguro para el esmalte y activación LED.",
        "detail_en": "We protect your gums, apply a professional whitening gel in controlled cycles and finish with a remineralising treatment. Results are checked against a shade guide together.",
        "detail_es": "Protegemos tus encías, aplicamos un gel blanqueante profesional en ciclos controlados y terminamos con un tratamiento remineralizante. Comprobamos el resultado con una guía de tonos.",
        "steps_en": ["Shade assessment", "Gel cycles with LED light", "Remineralising finish"],
        "steps_es": ["Valoración del tono", "Ciclos de gel con luz LED", "Acabado remineralizante"],
    },
    {
        "slug": "porcelain-veneers",
        "category": "aesthetic",
        "icon": "💎",
        "price": 420,
        "minutes": 120,
        "name_en": "Porcelain veneers",
        "name_es": "Carillas de porcelana",
        "short_en": "Ultra-thin ceramic shells that redesign shape, colour and harmony of your smile.",
        "short_es": "Láminas cerámicas ultrafinas que rediseñan forma, color y armonía de tu sonrisa.",
        "detail_en": "We design your smile digitally first, test a mock-up you can approve, and then bond handcrafted porcelain veneers with minimal enamel preparation.",
        "detail_es": "Primero diseñamos tu sonrisa digitalmente, pruebas una maqueta que puedes aprobar y después adherimos carillas de porcelana artesanales con mínima preparación del esmalte.",
        "steps_en": ["Digital smile design", "Try-in mock-up", "Bonding of final veneers"],
        "steps_es": ["Diseño digital de la sonrisa", "Prueba de la maqueta", "Adhesión de las carillas finales"],
    },
    {
        "slug": "invisible-aligners",
        "category": "orthodontics",
        "icon": "😁",
        "price": 2400,
        "minutes": 60,
        "name_en": "Invisible aligners",
        "name_es": "Alineadores invisibles",
        "short_en": "Removable, nearly invisible trays that straighten teeth step by step.",
        "short_es": "Férulas removibles casi invisibles que alinean los dientes paso a paso.",
        "detail_en": "A digital scan replaces messy impressions. You receive a sequence of custom trays, change them every two weeks and visit us for short progress reviews.",
        "detail_es": "Un escaneo digital sustituye a las impresiones incómodas. Recibes una secuencia de férulas a medida, las cambias cada dos semanas y vienes a revisiones breves de progreso.",
        "steps_en": ["Digital scan and 3D plan", "Custom tray sequence", "Progress reviews and retainer"],
        "steps_es": ["Escaneo digital y plan 3D", "Secuencia de férulas a medida", "Revisiones de progreso y retenedor"],
    },
    {
        "slug": "childrens-dentistry",
        "category": "preventive",
        "icon": "🧒",
        "price": 35,
        "minutes": 30,
        "name_en": "Children's dentistry",
        "name_es": "Odontopediatría",
        "short_en": "Friendly first visits, fluoride and sealants that make the dentist a good place.",
        "short_es": "Primeras visitas amables, flúor y selladores para que el dentista sea un buen lugar.",
        "detail_en": "Short, playful appointments with a tell-show-do approach, fluoride varnish, fissure sealants and guidance for parents on brushing and diet.",
        "detail_es": "Citas cortas y divertidas con enfoque de contar-mostrar-hacer, barniz de flúor, selladores de fisuras y guía para madres y padres sobre cepillado y dieta.",
        "steps_en": ["Friendly introduction", "Check-up and fluoride", "Advice for parents"],
        "steps_es": ["Presentación amable", "Revisión y flúor", "Consejos para la familia"],
    },
    {
        "slug": "root-canal-therapy",
        "category": "restorative",
        "icon": "🌿",
        "price": 210,
        "minutes": 90,
        "name_en": "Root canal therapy",
        "name_es": "Endodoncia",
        "short_en": "Save a painful tooth by cleaning and sealing its inner canals under microscope.",
        "short_es": "Salva un diente dolorido limpiando y sellando sus conductos internos con microscopio.",
        "detail_en": "Using rotary instruments and magnification, we remove the infected pulp, disinfect the canals and seal them, then protect the tooth with a restoration or crown.",
        "detail_es": "Con instrumentos rotatorios y magnificación retiramos la pulpa infectada, desinfectamos los conductos y los sellamos; después protegemos el diente con una restauración o corona.",
        "steps_en": ["Diagnosis and anaesthesia", "Cleaning and disinfection", "Sealing and protection"],
        "steps_es": ["Diagnóstico y anestesia", "Limpieza y desinfección", "Sellado y protección"],
    },
    {
        "slug": "gum-health-programme",
        "category": "preventive",
        "icon": "🩺",
        "price": 120,
        "minutes": 60,
        "name_en": "Gum health programme",
        "name_es": "Programa de salud de encías",
        "short_en": "Deep cleaning and maintenance plan for bleeding or receding gums.",
        "short_es": "Limpieza profunda y plan de mantenimiento para encías que sangran o se retraen.",
        "detail_en": "We measure gum pockets, clean below the gumline in sections and build a maintenance rhythm with reviews every three to six months.",
        "detail_es": "Medimos las bolsas periodontales, limpiamos bajo la encía por secciones y creamos un ritmo de mantenimiento con revisiones cada tres a seis meses.",
        "steps_en": ["Gum charting", "Deep cleaning by sections", "Maintenance reviews"],
        "steps_es": ["Registro periodontal", "Limpieza profunda por secciones", "Revisiones de mantenimiento"],
    },
]

TEAM = [
    {
        "initials": "EM",
        "name": "Dr. Elena Marín",
        "role_en": "Clinical director · Implants",
        "role_es": "Directora clínica · Implantes",
        "bio_en": "Fifteen years placing implants with 3D-guided surgery and a calm, explanatory style.",
        "bio_es": "Quince años colocando implantes con cirugía guiada 3D y un estilo tranquilo y explicativo.",
    },
    {
        "initials": "JT",
        "name": "Dr. Jonas Lindqvist",
        "role_en": "Orthodontics · Invisible aligners",
        "role_es": "Ortodoncia · Alineadores invisibles",
        "bio_en": "Digital orthodontics specialist who plans every movement before the first tray.",
        "bio_es": "Especialista en ortodoncia digital que planifica cada movimiento antes de la primera férula.",
    },
    {
        "initials": "AS",
        "name": "Dr. Amara Sy",
        "role_en": "Aesthetic dentistry · Children",
        "role_es": "Odontología estética · Infantil",
        "bio_en": "Veneers, whitening and the studio's favourite first visits for young patients.",
        "bio_es": "Carillas, blanqueamiento y las primeras visitas favoritas del estudio para pacientes pequeños.",
    },
    {
        "initials": "RP",
        "name": "Rubén Paredes",
        "role_en": "Dental hygienist · Gum health",
        "role_es": "Higienista dental · Salud de encías",
        "bio_en": "Preventive care, gum programmes and honest advice on brushes, floss and habits.",
        "bio_es": "Prevención, programas de encías y consejos honestos sobre cepillos, hilo dental y hábitos.",
    },
]

TIME_SLOTS = ["09:00", "10:30", "12:00", "16:00", "17:30", "19:00"]

# Appointments requested during this server run (demo only, in memory).
APPOINTMENTS: list[dict] = []


def treatment_by_slug(slug: str) -> dict | None:
    return next((t for t in TREATMENTS if t["slug"] == slug), None)


def make_confirmation_code() -> str:
    alphabet = string.ascii_uppercase + string.digits
    return "ND-" + "".join(secrets.choice(alphabet) for _ in range(6))


@app.context_processor
def inject_globals() -> dict:
    return {"year": date.today().year, "categories": CATEGORIES}


@app.route("/")
def index():
    featured = [t for t in TREATMENTS if t["slug"] in
                ("check-up-and-cleaning", "invisible-aligners", "teeth-whitening")]
    return render_template("index.html", featured=featured, team=TEAM[:3])


@app.route("/treatments")
def treatments():
    category = request.args.get("category", "all")
    if category != "all" and category not in {c["slug"] for c in CATEGORIES}:
        abort(404)
    visible = [t for t in TREATMENTS if category == "all" or t["category"] == category]
    return render_template("treatments.html", treatments=visible, active=category)


@app.route("/treatments/<slug>")
def treatment_detail(slug: str):
    treatment = treatment_by_slug(slug)
    if treatment is None:
        abort(404)
    related = [t for t in TREATMENTS
               if t["category"] == treatment["category"] and t["slug"] != slug][:3]
    return render_template("treatment.html", t=treatment, related=related)


@app.route("/team")
def team():
    return render_template("team.html", team=TEAM)


@app.route("/book", methods=["GET", "POST"])
def book():
    errors: list[str] = []
    form = {"name": "", "treatment": request.args.get("treatment", ""),
            "date": "", "time": "", "notes": ""}
    if request.method == "POST":
        form = {key: request.form.get(key, "").strip() for key in form}
        if len(form["name"]) < 2:
            errors.append("name")
        if treatment_by_slug(form["treatment"]) is None:
            errors.append("treatment")
        try:
            chosen = date.fromisoformat(form["date"])
            if chosen < date.today():
                errors.append("date")
        except ValueError:
            errors.append("date")
        if form["time"] not in TIME_SLOTS:
            errors.append("time")
        if not errors:
            appointment = {**form, "code": make_confirmation_code()}
            APPOINTMENTS.append(appointment)
            return redirect(url_for("booked", code=appointment["code"]))
    return render_template("book.html", treatments=TREATMENTS, slots=TIME_SLOTS,
                           form=form, errors=errors, today=date.today().isoformat())


@app.route("/booked/<code>")
def booked(code: str):
    appointment = next((a for a in APPOINTMENTS if a["code"] == code), None)
    if appointment is None:
        abort(404)
    treatment = treatment_by_slug(appointment["treatment"])
    return render_template("booked.html", a=appointment, t=treatment)


@app.route("/contact")
def contact():
    return render_template("contact.html")


@app.errorhandler(404)
def not_found(_error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True, port=5000)
