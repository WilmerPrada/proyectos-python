"""Form & Field Architecture Studio — a fictional Flask portfolio site.

Original practice project by Wilmer Prada. All studio, project and people
names are invented. Data lives in memory; the consultation form validates
on the server and returns a confirmation code without storing anything.
"""

from __future__ import annotations

import re
import secrets
from datetime import date

from flask import Flask, abort, render_template, request

app = Flask(__name__)

# ---------------------------------------------------------------------------
# In-memory catalogue: 9 fictional projects across 4 categories.
# ---------------------------------------------------------------------------
PROJECTS = [
    {
        "slug": "courtyard-house",
        "title": "Courtyard House",
        "category": "Residential",
        "category_es": "Residencial",
        "location": "Valdemar Hills",
        "year": 2025,
        "area": 214,
        "status": "Completed",
        "status_es": "Terminado",
        "tone": "clay",
        "summary_en": "A family home folded around a shaded limestone courtyard, with deep reveals that keep summer rooms cool without machinery.",
        "summary_es": "Una vivienda familiar articulada en torno a un patio de caliza en sombra, con huecos profundos que mantienen frescas las estancias en verano sin maquinaria.",
        "materials_en": "Limestone, lime render, oak, terracotta tile",
        "materials_es": "Caliza, revoco de cal, roble, teja de terracota",
        "highlight_en": "Rainwater is collected from every roof plane and reused for the courtyard garden, cutting irrigation demand by roughly two thirds.",
        "highlight_es": "El agua de lluvia se recoge de cada faldón de cubierta y se reutiliza en el jardín del patio, reduciendo el riego en torno a dos tercios.",
    },
    {
        "slug": "ridge-lookout-pavilion",
        "title": "Ridge Lookout Pavilion",
        "category": "Cultural",
        "category_es": "Cultural",
        "location": "Sierra Alba Trail",
        "year": 2024,
        "area": 96,
        "status": "Completed",
        "status_es": "Terminado",
        "tone": "sage",
        "summary_en": "A small public pavilion of rammed earth and steel that frames three mountain views and shelters hikers from the north wind.",
        "summary_es": "Un pequeño pabellón público de tierra compactada y acero que enmarca tres vistas de montaña y protege a los senderistas del viento del norte.",
        "materials_en": "Rammed earth, weathering steel, pine",
        "materials_es": "Tierra compactada, acero corten, pino",
        "highlight_en": "Every wall was built from soil excavated on the same slope, so no material travelled more than a few hundred metres.",
        "highlight_es": "Cada muro se construyó con tierra excavada en la misma ladera, así que ningún material viajó más de unos cientos de metros.",
    },
    {
        "slug": "atelier-north-workspace",
        "title": "Atelier North Workspace",
        "category": "Workplace",
        "category_es": "Laboral",
        "location": "Old Print District",
        "year": 2025,
        "area": 640,
        "status": "Completed",
        "status_es": "Terminado",
        "tone": "slate",
        "summary_en": "A former print works converted into daylit studios around a shared stair, keeping the original brick shell and saw-tooth roof.",
        "summary_es": "Una antigua imprenta convertida en estudios luminosos en torno a una escalera compartida, conservando la envolvente de ladrillo y la cubierta dentada.",
        "materials_en": "Reclaimed brick, steel, cork, glass",
        "materials_es": "Ladrillo recuperado, acero, corcho, vidrio",
        "highlight_en": "Ninety percent of the existing structure was retained, and the new work is fully reversible if the building changes use again.",
        "highlight_es": "Se conservó el noventa por ciento de la estructura existente y la obra nueva es totalmente reversible si el edificio cambia de uso.",
    },
    {
        "slug": "terraced-garden-library",
        "title": "Terraced Garden Library",
        "category": "Cultural",
        "category_es": "Cultural",
        "location": "Ribera Alta",
        "year": 2026,
        "area": 1180,
        "status": "In progress",
        "status_es": "En curso",
        "tone": "olive",
        "summary_en": "A neighbourhood library stepping down a slope in planted terraces, so every reading room opens directly onto a garden.",
        "summary_es": "Una biblioteca de barrio que desciende por una ladera en terrazas ajardinadas, de modo que cada sala de lectura se abre directamente a un jardín.",
        "materials_en": "Board-formed concrete, chestnut, green roof planting",
        "materials_es": "Hormigón visto con encofrado de tabla, castaño, cubierta vegetal",
        "highlight_en": "The planted roofs slow stormwater runoff and give the reading rooms a quiet, green outlook in every season.",
        "highlight_es": "Las cubiertas vegetales frenan la escorrentía y dan a las salas una vista verde y tranquila en todas las estaciones.",
    },
    {
        "slug": "stone-barn-retreat",
        "title": "Stone Barn Retreat",
        "category": "Residential",
        "category_es": "Residencial",
        "location": "Campo Seco",
        "year": 2023,
        "area": 158,
        "status": "Completed",
        "status_es": "Terminado",
        "tone": "sand",
        "summary_en": "A ruined agricultural barn rebuilt as a quiet weekend retreat, with one tall window cut toward the evening light.",
        "summary_es": "Un pajar agrícola en ruina reconstruido como refugio tranquilo de fin de semana, con una ventana alta orientada a la luz de la tarde.",
        "materials_en": "Field stone, lime mortar, ash timber",
        "materials_es": "Piedra del lugar, mortero de cal, madera de fresno",
        "highlight_en": "The original stone walls were repaired rather than replaced, keeping the marks of two centuries of farm work.",
        "highlight_es": "Los muros originales de piedra se repararon en lugar de sustituirse, conservando las marcas de dos siglos de trabajo agrícola.",
    },
    {
        "slug": "canal-market-hall",
        "title": "Canal Market Hall",
        "category": "Workplace",
        "category_es": "Laboral",
        "location": "Port Senda",
        "year": 2026,
        "area": 2300,
        "status": "Design stage",
        "status_es": "En diseño",
        "tone": "teal",
        "summary_en": "A covered market of slender timber arches beside a canal, designed for shade, cross-breezes and flexible stalls.",
        "summary_es": "Un mercado cubierto de esbeltos arcos de madera junto a un canal, diseñado para la sombra, la ventilación cruzada y puestos flexibles.",
        "materials_en": "Glulam timber, terracotta screen, polished concrete",
        "materials_es": "Madera laminada, celosía de terracota, hormigón pulido",
        "highlight_en": "The arched roof collects daylight through a central slot, so the hall needs almost no artificial light by day.",
        "highlight_es": "La cubierta abovedada recoge luz por una ranura central, así que el mercado apenas necesita luz artificial de día.",
    },
    {
        "slug": "olive-grove-school",
        "title": "Olive Grove School",
        "category": "Cultural",
        "category_es": "Cultural",
        "location": "Llano Verde",
        "year": 2024,
        "area": 1950,
        "status": "Completed",
        "status_es": "Terminado",
        "tone": "olive",
        "summary_en": "A primary school arranged as small classroom houses between existing olive trees, each with its own shaded porch.",
        "summary_es": "Una escuela primaria organizada como pequeñas casas-aula entre olivos existentes, cada una con su propio porche en sombra.",
        "materials_en": "Ceramic block, timber shutters, gravel courtyards",
        "materials_es": "Bloque cerámico, contraventanas de madera, patios de grava",
        "highlight_en": "No mature tree was removed; the plan bends around the grove and children learn under the same canopy year-round.",
        "highlight_es": "No se retiró ningún árbol maduro; la planta se adapta al olivar y los niños aprenden bajo la misma sombra todo el año.",
    },
    {
        "slug": "hillside-cluster-homes",
        "title": "Hillside Cluster Homes",
        "category": "Residential",
        "category_es": "Residencial",
        "location": "Loma Clara",
        "year": 2026,
        "area": 1480,
        "status": "In progress",
        "status_es": "En curso",
        "tone": "clay",
        "summary_en": "Twelve compact homes sharing a stepped garden, each oriented for winter sun and a private terrace view.",
        "summary_es": "Doce viviendas compactas que comparten un jardín escalonado, cada una orientada al sol de invierno y con terraza privada.",
        "materials_en": "Insulated ceramic block, lime wash, aluminium shutters",
        "materials_es": "Bloque cerámico aislante, encalado, contraventanas de aluminio",
        "highlight_en": "Shared walls and a common garden keep the footprint small while every home still gets cross-ventilation.",
        "highlight_es": "Las medianeras compartidas y el jardín común reducen la huella sin que ninguna vivienda pierda ventilación cruzada.",
    },
    {
        "slug": "riverbank-visitor-centre",
        "title": "Riverbank Visitor Centre",
        "category": "Landscape",
        "category_es": "Paisaje",
        "location": "Vega del Río",
        "year": 2025,
        "area": 420,
        "status": "Completed",
        "status_es": "Terminado",
        "tone": "teal",
        "summary_en": "A low visitor centre on stilts above a floodplain, with boardwalks that return the riverbank to walkers and wildlife.",
        "summary_es": "Un centro de visitantes bajo, sobre pilotes en una llanura de inundación, con pasarelas que devuelven la ribera a paseantes y fauna.",
        "materials_en": "Thermally treated pine, galvanised steel, reed screens",
        "materials_es": "Pino termotratado, acero galvanizado, pantallas de caña",
        "highlight_en": "The building is designed to flood safely: services sit high, and ground-level panels can be lifted away in minutes.",
        "highlight_es": "El edificio está pensado para inundarse sin daño: las instalaciones van altas y los paneles bajos se retiran en minutos.",
    },
]

CATEGORIES = ["All", "Residential", "Cultural", "Workplace", "Landscape"]

SERVICES = [
    {
        "icon": "✏️",
        "title_en": "Feasibility & Brief",
        "title_es": "Viabilidad y programa",
        "text_en": "Site studies, planning checks and a clear written brief before any drawing begins, so budget and ambition stay aligned.",
        "text_es": "Estudios del lugar, comprobaciones urbanísticas y un programa escrito claro antes de dibujar, para alinear presupuesto y ambición.",
    },
    {
        "icon": "📐",
        "title_en": "Architecture & Interiors",
        "title_es": "Arquitectura e interiores",
        "text_en": "Concept to construction documents for homes, workplaces and public buildings, with materials chosen for a long life.",
        "text_es": "Del concepto a los documentos de obra para viviendas, espacios de trabajo y edificios públicos, con materiales duraderos.",
    },
    {
        "icon": "🌿",
        "title_en": "Landscape & Retrofit",
        "title_es": "Paisaje y rehabilitación",
        "text_en": "Gardens, courtyards and careful energy retrofits that improve old buildings instead of replacing them.",
        "text_es": "Jardines, patios y rehabilitaciones energéticas cuidadosas que mejoran los edificios antiguos en lugar de sustituirlos.",
    },
]

PROCESS = [
    ("Listen", "Escuchar", "We walk the site together and write down what the place already does well.", "Recorremos el lugar juntos y anotamos lo que ya funciona bien."),
    ("Sketch", "Esbozar", "Loose models and drawings test light, shade and movement before detail.", "Maquetas y dibujos sueltos prueban luz, sombra y recorridos antes del detalle."),
    ("Refine", "Afinar", "Structure, materials and cost are developed together, never in isolation.", "Estructura, materiales y coste se desarrollan juntos, nunca por separado."),
    ("Build", "Construir", "We stay on site with the builders so the intent survives every decision.", "Acompañamos la obra junto a los constructores para cuidar la intención en cada decisión."),
]

TEAM = [
    ("Elena Marín", "Founding Architect", "Arquitecta fundadora", "Leads design and believes every project should start with a walk, not a screen.", "Dirige el diseño y cree que cada proyecto debe empezar con un paseo, no con una pantalla."),
    ("Tomás Rey", "Technical Director", "Director técnico", "Turns sketches into buildable details and keeps budgets honest from day one.", "Convierte esbozos en detalles construibles y mantiene los presupuestos honestos desde el primer día."),
    ("Priya Nair", "Landscape Architect", "Arquitecta paisajista", "Designs courtyards, roofs and riverbanks as rooms without ceilings.", "Diseña patios, cubiertas y riberas como estancias sin techo."),
    ("Jonas Feld", "Retrofit Specialist", "Especialista en rehabilitación", "Finds the second life in barns, print works and tired apartment blocks.", "Encuentra la segunda vida en pajares, imprentas y bloques de viviendas cansados."),
]

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@app.context_processor
def inject_globals():
    return {"current_year": date.today().year, "categories": CATEGORIES}


@app.route("/")
def home():
    featured = [p for p in PROJECTS if p["slug"] in
                ("courtyard-house", "terraced-garden-library", "canal-market-hall")]
    stats = {
        "projects": len(PROJECTS) * 7,
        "completed": sum(1 for p in PROJECTS if p["status"] == "Completed") * 6,
        "area": sum(p["area"] for p in PROJECTS),
        "years": 14,
    }
    return render_template("home.html", featured=featured, services=SERVICES,
                           process=PROCESS, stats=stats)


@app.route("/projects")
def projects():
    category = request.args.get("category", "All")
    query = request.args.get("q", "").strip().lower()
    if category not in CATEGORIES:
        category = "All"
    results = PROJECTS
    if category != "All":
        results = [p for p in results if p["category"] == category]
    if query:
        results = [p for p in results if query in p["title"].lower()
                   or query in p["location"].lower()
                   or query in p["summary_en"].lower()]
    return render_template("projects.html", projects=results,
                           active_category=category, query=request.args.get("q", ""))


@app.route("/projects/<slug>")
def project_detail(slug):
    project = next((p for p in PROJECTS if p["slug"] == slug), None)
    if project is None:
        abort(404)
    related = [p for p in PROJECTS
               if p["category"] == project["category"] and p["slug"] != slug][:3]
    if len(related) < 3:
        related += [p for p in PROJECTS
                    if p not in related and p["slug"] != slug][: 3 - len(related)]
    return render_template("project_detail.html", project=project, related=related)


@app.route("/studio")
def studio():
    return render_template("studio.html", team=TEAM, process=PROCESS)


@app.route("/services")
def services():
    return render_template("services.html", services=SERVICES, process=PROCESS)


@app.route("/contact", methods=["GET", "POST"])
def contact():
    errors = {}
    form = {"name": "", "email": "", "project_type": "Residential",
            "budget": "", "message": ""}
    confirmation = None
    if request.method == "POST":
        form = {key: request.form.get(key, "").strip() for key in form}
        if len(form["name"]) < 2:
            errors["name"] = ("Please tell us your name (at least 2 characters).",
                              "Cuéntanos tu nombre (al menos 2 caracteres).")
        if not EMAIL_RE.match(form["email"]):
            errors["email"] = ("Please enter a valid email address.",
                               "Introduce una dirección de correo válida.")
        if form["project_type"] not in CATEGORIES[1:]:
            errors["project_type"] = ("Please choose a project type.",
                                      "Elige un tipo de proyecto.")
        if form["budget"]:
            try:
                if int(form["budget"]) < 0:
                    raise ValueError
            except ValueError:
                errors["budget"] = ("Budget must be a whole number of euros, or left blank.",
                                    "El presupuesto debe ser un número entero de euros, o déjalo en blanco.")
        if len(form["message"]) < 20:
            errors["message"] = ("Tell us a little more about the site and your goals (at least 20 characters).",
                                 "Cuéntanos algo más sobre el lugar y tus objetivos (al menos 20 caracteres).")
        if not errors:
            confirmation = "FF-" + secrets.token_hex(3).upper()
    return render_template("contact.html", errors=errors, form=form,
                           confirmation=confirmation)


@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
