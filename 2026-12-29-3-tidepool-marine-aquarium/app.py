"""Tidepool Marine Aquarium — fictional practice site by Wilmer Prada.

A complete multi-page Flask application: exhibit catalogue with server-side
filtering and search, exhibit detail pages, events, a ticket booking form
with server-side validation and price calculation, and a conservation page.
All content is fictional and original; nothing is stored or sent anywhere.
"""

import re
import secrets
from datetime import date

from flask import Flask, abort, render_template, request

app = Flask(__name__)

# ---------------------------------------------------------------------------
# In-memory data (fictional)
# ---------------------------------------------------------------------------

ZONES = ["Open Ocean", "Coral Reef", "Rivers & Wetlands"]

EXHIBITS = [
    {
        "slug": "blue-passage",
        "name": "The Blue Passage",
        "name_es": "El Paso Azul",
        "zone": "Open Ocean",
        "zone_es": "Océano abierto",
        "emoji": "🦈",
        "species": 42,
        "volume": "2.4 million litres",
        "temp": "21 °C",
        "minutes": 25,
        "tagline": "Walk through a 30-metre tunnel while sharks and rays glide overhead.",
        "tagline_es": "Camina por un túnel de 30 metros mientras tiburones y rayas pasan sobre ti.",
        "description": "Our largest habitat recreates a temperate ocean current. "
        "Sand tiger sharks, cownose rays and a swirling school of mackerel "
        "share one continuous loop of water, filtered every ninety minutes.",
        "description_es": "Nuestro hábitat más grande recrea una corriente oceánica templada. "
        "Tiburones tigre de arena, rayas y un banco de caballas comparten un circuito "
        "continuo de agua que se filtra cada noventa minutos.",
        "highlight": "Daily diver talk at 12:30",
        "highlight_es": "Charla diaria con buzos a las 12:30",
        "featured": True,
    },
    {
        "slug": "kelp-forest",
        "name": "Kelp Forest",
        "name_es": "Bosque de Kelp",
        "zone": "Open Ocean",
        "zone_es": "Océano abierto",
        "emoji": "🌿",
        "species": 28,
        "volume": "640,000 litres",
        "temp": "14 °C",
        "minutes": 15,
        "tagline": "Towering kelp, garibaldi fish and a surge machine that breathes like the tide.",
        "tagline_es": "Kelp gigante, peces garibaldi y una máquina de oleaje que respira como la marea.",
        "description": "A chilled, sunlit forest of giant kelp anchored to a rocky reef. "
        "A surge tank pushes water back and forth so the fronds sway exactly as "
        "they would on a wild Pacific coast.",
        "description_es": "Un bosque frío e iluminado de kelp gigante anclado a un arrecife rocoso. "
        "Un tanque de oleaje mueve el agua para que las frondas se balanceen como en "
        "una costa salvaje del Pacífico.",
        "highlight": "Feeding at 11:00 and 16:00",
        "highlight_es": "Alimentación a las 11:00 y 16:00",
        "featured": True,
    },
    {
        "slug": "penguin-cove",
        "name": "Penguin Cove",
        "name_es": "Bahía de los Pingüinos",
        "zone": "Open Ocean",
        "zone_es": "Océano abierto",
        "emoji": "🐧",
        "species": 6,
        "volume": "380,000 litres",
        "temp": "9 °C",
        "minutes": 15,
        "tagline": "A rocky shoreline where our colony porpoises through icy water.",
        "tagline_es": "Una orilla rocosa donde nuestra colonia nada en agua helada.",
        "description": "Fourteen gentoo penguins nest on artificial rock above a deep, "
        "cold pool. Underwater windows put you at eye level with birds that "
        "'fly' faster than most fish can swim.",
        "description_es": "Catorce pingüinos papúa anidan sobre roca artificial junto a una "
        "piscina profunda y fría. Las ventanas submarinas te ponen a su altura: "
        "«vuelan» más rápido de lo que nadan muchos peces.",
        "highlight": "March of the penguins, 10:30",
        "highlight_es": "Desfile de pingüinos, 10:30",
        "featured": False,
    },
    {
        "slug": "coral-gardens",
        "name": "Coral Gardens",
        "name_es": "Jardines de Coral",
        "zone": "Coral Reef",
        "zone_es": "Arrecife de coral",
        "emoji": "🪸",
        "species": 96,
        "volume": "210,000 litres",
        "temp": "26 °C",
        "minutes": 20,
        "tagline": "Living coral grown in-house, from frag to reef over nine years.",
        "tagline_es": "Coral vivo cultivado aquí, de fragmento a arrecife en nueve años.",
        "description": "Every coral in this gallery was propagated in our nursery rather "
        "than collected from the wild. Clownfish, anthias and a resident "
        "green moray keep the garden busy from dawn to dusk.",
        "description_es": "Cada coral de esta galería se propagó en nuestro vivero en lugar de "
        "extraerse del mar. Peces payaso, antias y una morena verde residente "
        "mantienen el jardín activo todo el día.",
        "highlight": "Coral nursery viewing window",
        "highlight_es": "Ventana al vivero de coral",
        "featured": True,
    },
    {
        "slug": "jellyfish-drift",
        "name": "Jellyfish Drift",
        "name_es": "Deriva de Medusas",
        "zone": "Coral Reef",
        "zone_es": "Arrecife de coral",
        "emoji": "🪼",
        "species": 9,
        "volume": "45,000 litres",
        "temp": "18 °C",
        "minutes": 10,
        "tagline": "A dark, quiet room of pulsing light — our most photographed gallery.",
        "tagline_es": "Una sala oscura y tranquila de luz pulsante: nuestra galería más fotografiada.",
        "description": "Moon jellies and Pacific sea nettles drift in circular tanks with "
        "no corners to get stuck in. Slowly shifting backlighting turns the "
        "whole room into a living lava lamp.",
        "description_es": "Medusas luna y ortigas de mar del Pacífico derivan en tanques circulares "
        "sin esquinas. La luz trasera cambia lentamente y convierte la sala en "
        "una lámpara de lava viviente.",
        "highlight": "Low-sensory quiet hour, Sundays 09:00",
        "highlight_es": "Hora tranquila de baja estimulación, domingos 09:00",
        "featured": False,
    },
    {
        "slug": "seahorse-nursery",
        "name": "Seahorse Nursery",
        "name_es": "Guardería de Caballitos de Mar",
        "zone": "Coral Reef",
        "zone_es": "Arrecife de coral",
        "emoji": "🐙",
        "species": 12,
        "volume": "18,000 litres",
        "temp": "24 °C",
        "minutes": 10,
        "tagline": "Tiny seagrass meadows, pipefish and the world's slowest swimmers.",
        "tagline_es": "Praderas de hierba marina, peces pipa y los nadadores más lentos del mundo.",
        "description": "Lined seahorses grip seagrass stems with curled tails while fry "
        "grow up in protected side tanks. Our breeding programme has released "
        "juveniles to three partner aquariums.",
        "description_es": "Los caballitos de mar se agarran a la hierba marina con la cola mientras "
        "las crías crecen en tanques protegidos. Nuestro programa de cría ha "
        "enviado juveniles a tres acuarios asociados.",
        "highlight": "Fry viewing microscope station",
        "highlight_es": "Estación con microscopio para ver crías",
        "featured": False,
    },
    {
        "slug": "amazon-floodplain",
        "name": "Amazon Floodplain",
        "name_es": "Llanura del Amazonas",
        "zone": "Rivers & Wetlands",
        "zone_es": "Ríos y humedales",
        "emoji": "🐠",
        "species": 54,
        "volume": "320,000 litres",
        "temp": "27 °C",
        "minutes": 20,
        "tagline": "A flooded forest that rises and falls with a simulated rainy season.",
        "tagline_es": "Un bosque inundado que sube y baja con una temporada de lluvias simulada.",
        "description": "Arapaima, discus and red-bellied piranha move between tree trunks "
        "as the water level changes across the year, just as it does in the "
        "real Amazon basin.",
        "description_es": "Arapaimas, peces disco y pirañas de vientre rojo se mueven entre troncos "
        "mientras el nivel del agua cambia durante el año, igual que en la "
        "cuenca real del Amazonas.",
        "highlight": "Rain simulation every hour",
        "highlight_es": "Simulación de lluvia cada hora",
        "featured": False,
    },
    {
        "slug": "otter-bank",
        "name": "Otter Bank",
        "name_es": "Orilla de las Nutrias",
        "zone": "Rivers & Wetlands",
        "zone_es": "Ríos y humedales",
        "emoji": "🦦",
        "species": 8,
        "volume": "95,000 litres",
        "temp": "16 °C",
        "minutes": 15,
        "tagline": "River otters, a waterfall slide and endless pebble juggling.",
        "tagline_es": "Nutrias de río, un tobogán de cascada y malabares infinitos con piedras.",
        "description": "Our three rescued river otters share a bank with native fish and a "
        "waterfall they treat as a personal slide. Enrichment toys rotate "
        "daily so no two visits look the same.",
        "description_es": "Nuestras tres nutrias rescatadas comparten orilla con peces nativos y una "
        "cascada que usan como tobogán personal. Los juguetes rotan a diario, "
        "así que ninguna visita es igual.",
        "highlight": "Enrichment session at 14:00",
        "highlight_es": "Sesión de enriquecimiento a las 14:00",
        "featured": False,
    },
    {
        "slug": "mangrove-roots",
        "name": "Mangrove Roots",
        "name_es": "Raíces de Manglar",
        "zone": "Rivers & Wetlands",
        "zone_es": "Ríos y humedales",
        "emoji": "🦀",
        "species": 37,
        "volume": "120,000 litres",
        "temp": "25 °C",
        "minutes": 15,
        "tagline": "Where the river meets the sea: mudskippers, crabs and archerfish.",
        "tagline_es": "Donde el río se encuentra con el mar: peces del fango, cangrejos y peces arquero.",
        "description": "A brackish shoreline of mangrove roots shelters juvenile fish from "
        "predators. Archerfish spit jets of water at targets above the "
        "surface — ask a keeper for a demonstration.",
        "description_es": "Una orilla salobre de raíces de manglar protege a los peces juveniles. "
        "Los peces arquero lanzan chorros de agua a objetivos sobre la "
        "superficie: pide una demostración a un cuidador.",
        "highlight": "Archerfish demo at 13:00",
        "highlight_es": "Demostración del pez arquero a las 13:00",
        "featured": False,
    },
]

EVENTS = [
    {"day": "Every day", "day_es": "Todos los días", "time": "12:30",
     "title": "Diver Talk in the Blue Passage", "title_es": "Charla con buzos en el Paso Azul",
     "place": "Open Ocean tunnel", "place_es": "Túnel del Océano abierto"},
    {"day": "Saturdays", "day_es": "Sábados", "time": "10:00",
     "title": "Family Tidepool Lab", "title_es": "Laboratorio familiar de pozas",
     "place": "Learning centre", "place_es": "Centro de aprendizaje"},
    {"day": "Sundays", "day_es": "Domingos", "time": "09:00",
     "title": "Quiet Hour (low sensory)", "title_es": "Hora tranquila (baja estimulación)",
     "place": "Whole aquarium", "place_es": "Todo el acuario"},
    {"day": "First Friday monthly", "day_es": "Primer viernes de cada mes", "time": "19:30",
     "title": "After Dark: Adults' Night", "title_es": "Al anochecer: noche de adultos",
     "place": "Coral Reef gallery", "place_es": "Galería del Arrecife de coral"},
    {"day": "Wednesdays", "day_es": "Miércoles", "time": "15:00",
     "title": "Behind the Glass Tour", "title_es": "Visita tras el cristal",
     "place": "Meets at the entrance", "place_es": "Punto de encuentro: entrada"},
    {"day": "School holidays", "day_es": "Vacaciones escolares", "time": "11:30",
     "title": "Young Marine Biologists", "title_es": "Jóvenes biólogos marinos",
     "place": "Learning centre", "place_es": "Centro de aprendizaje"},
]

TICKET_PRICES = {"adult": 18, "child": 11, "senior": 13}
TIME_SLOTS = ["09:30", "11:00", "12:30", "14:00", "15:30", "17:00"]

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def find_exhibit(slug):
    for exhibit in EXHIBITS:
        if exhibit["slug"] == slug:
            return exhibit
    return None


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def home():
    featured = [e for e in EXHIBITS if e["featured"]]
    stats = {
        "exhibits": len(EXHIBITS),
        "species": sum(e["species"] for e in EXHIBITS),
        "litres": "3.9M",
        "rescued": 214,
    }
    return render_template("home.html", featured=featured, stats=stats, active="home")


@app.route("/exhibits")
def exhibits():
    zone = request.args.get("zone", "").strip()
    query = request.args.get("q", "").strip().lower()
    results = EXHIBITS
    if zone in ZONES:
        results = [e for e in results if e["zone"] == zone]
    if query:
        results = [
            e for e in results
            if query in e["name"].lower()
            or query in e["tagline"].lower()
            or query in e["zone"].lower()
        ]
    return render_template(
        "exhibits.html", exhibits=results, zones=ZONES,
        selected_zone=zone, query=request.args.get("q", ""), active="exhibits",
    )


@app.route("/exhibits/<slug>")
def exhibit_detail(slug):
    exhibit = find_exhibit(slug)
    if exhibit is None:
        abort(404)
    related = [e for e in EXHIBITS if e["zone"] == exhibit["zone"] and e["slug"] != slug]
    return render_template(
        "exhibit_detail.html", exhibit=exhibit, related=related, active="exhibits"
    )


@app.route("/events")
def events():
    return render_template("events.html", events=EVENTS, active="events")


@app.route("/conservation")
def conservation():
    return render_template("conservation.html", active="conservation")


@app.route("/visit", methods=["GET", "POST"])
def visit():
    errors = []
    confirmation = None
    form = {"name": "", "email": "", "date": "", "slot": TIME_SLOTS[0],
            "adult": 2, "child": 0, "senior": 0}

    if request.method == "POST":
        form["name"] = request.form.get("name", "").strip()
        form["email"] = request.form.get("email", "").strip()
        form["date"] = request.form.get("date", "").strip()
        form["slot"] = request.form.get("slot", "").strip()

        for kind in TICKET_PRICES:
            raw = request.form.get(kind, "0").strip()
            try:
                form[kind] = int(raw)
            except ValueError:
                form[kind] = -1

        if len(form["name"]) < 2:
            errors.append("Please enter your name.")
        if not EMAIL_RE.match(form["email"]):
            errors.append("Please enter a valid email address.")
        try:
            visit_date = date.fromisoformat(form["date"])
            if visit_date < date.today():
                errors.append("Please choose a date in the future.")
        except ValueError:
            errors.append("Please choose a visit date.")
        if form["slot"] not in TIME_SLOTS:
            errors.append("Please choose an entry time.")
        counts = [form[k] for k in TICKET_PRICES]
        if any(c < 0 or c > 20 for c in counts):
            errors.append("Ticket counts must be between 0 and 20.")
        elif sum(counts) == 0:
            errors.append("Please choose at least one ticket.")

        if not errors:
            total = sum(form[k] * TICKET_PRICES[k] for k in TICKET_PRICES)
            confirmation = {
                "code": "TP-" + secrets.token_hex(3).upper(),
                "name": form["name"],
                "date": form["date"],
                "slot": form["slot"],
                "tickets": sum(counts),
                "total": total,
            }

    return render_template(
        "visit.html", prices=TICKET_PRICES, slots=TIME_SLOTS,
        form=form, errors=errors, confirmation=confirmation, active="visit",
    )


@app.errorhandler(404)
def not_found(_error):
    return render_template("404.html", active=""), 404


if __name__ == "__main__":
    app.run(debug=True)
