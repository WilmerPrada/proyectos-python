"""PulseTrail Bike Studio — fictional practice site by Wilmer Prada.

© 2026 Wilmer Prada. All rights reserved.
"""
import re
import secrets
from datetime import date

from flask import Flask, abort, redirect, render_template, request, url_for

app = Flask(__name__)

SERVICES = [
    {"slug": "essential-tune-up", "name": "Essential Tune-Up", "category": "Repair",
     "price": 39, "duration": "Same day", "icon": "🔧",
     "summary": "Gears, brakes, chain and a full safety check for everyday rides.",
     "details": ["Gear and brake adjustment", "Chain lubrication", "Bolt and tyre check", "Safety report"]},
    {"slug": "full-overhaul", "name": "Full Overhaul", "category": "Repair",
     "price": 119, "duration": "2 days", "icon": "⚙️",
     "summary": "A deep strip-down, clean and rebuild that makes an old bike feel new.",
     "details": ["Full strip and deep clean", "New cables included", "Bearing inspection", "Test ride by our mechanic"]},
    {"slug": "brake-rescue", "name": "Brake Rescue", "category": "Repair",
     "price": 29, "duration": "2 hours", "icon": "🛑",
     "summary": "Squeaks, weak stopping or spongy levers fixed while you wait.",
     "details": ["Pad replacement options", "Hydraulic bleed", "Rotor trueing", "Lever reach set-up"]},
    {"slug": "city-rental", "name": "City Bike Rental", "category": "Rental",
     "price": 18, "duration": "Per day", "icon": "🚲",
     "summary": "Comfortable city bikes with lock, lights and helmet included.",
     "details": ["Helmet and lock included", "Lights fitted", "Free route map", "Damage cover option"]},
    {"slug": "gravel-rental", "name": "Gravel Bike Rental", "category": "Rental",
     "price": 42, "duration": "Per day", "icon": "🌾",
     "summary": "Drop-bar gravel bikes ready for river paths and weekend escapes.",
     "details": ["Tubeless tyres", "Frame bag included", "GPS mount", "Spare tube and pump"]},
    {"slug": "e-bike-rental", "name": "E-Bike Rental", "category": "Rental",
     "price": 49, "duration": "Per day", "icon": "⚡",
     "summary": "Pedal-assist bikes for hills, longer days and relaxed exploring.",
     "details": ["Up to 90 km range", "Charger included", "Helmet included", "Riding briefing"]},
    {"slug": "bike-fitting", "name": "Bike Fitting", "category": "Fitting",
     "price": 79, "duration": "90 minutes", "icon": "📐",
     "summary": "Saddle, cleats and cockpit set to your body to ride further, pain-free.",
     "details": ["Flexibility check", "Saddle height and setback", "Cleat alignment", "Written fit report"]},
    {"slug": "saddle-check", "name": "Saddle & Comfort Check", "category": "Fitting",
     "price": 25, "duration": "30 minutes", "icon": "🪑",
     "summary": "Try saddles on our test rig and leave with the right width and shape.",
     "details": ["Sit-bone measurement", "Test saddles", "Bar tape options", "Comfort tips"]},
    {"slug": "winter-ready", "name": "Winter-Ready Service", "category": "Repair",
     "price": 59, "duration": "Same day", "icon": "🧤",
     "summary": "Mudguards, lights, tyres and protection for dark, wet commutes.",
     "details": ["Mudguard fitting", "Light check", "Wet lube and protection", "Tyre advice"]},
]

ROUTES = [
    {"name": "River Loop", "distance": "18 km", "level": "Easy", "time": "1 h",
     "text": "Flat paths, coffee stops and a gentle return along the water."},
    {"name": "Old Town Circuit", "distance": "9 km", "level": "Easy", "time": "40 min",
     "text": "Quiet streets, plazas and the best viewpoints in the centre."},
    {"name": "Hillcrest Gravel", "distance": "46 km", "level": "Advanced", "time": "3 h",
     "text": "Climbs, gravel tracks and a long descent for confident riders."},
    {"name": "Sunset Ridge", "distance": "28 km", "level": "Medium", "time": "1 h 45 min",
     "text": "Rolling roads timed to finish as the light turns gold."},
]

BOOKINGS = []  # in-memory demo storage


def find_service(slug):
    return next((s for s in SERVICES if s["slug"] == slug), None)


@app.route("/")
def home():
    return render_template("index.html", featured=SERVICES[:3], routes=ROUTES[:3],
                           stats=[("4,800+", "bikes serviced"), ("320", "rental bikes"),
                                  ("4.9/5", "rider rating"), ("12", "years on the road")])


@app.route("/services")
def services():
    category = request.args.get("category", "All")
    query = request.args.get("q", "").strip().lower()
    items = [s for s in SERVICES
             if (category == "All" or s["category"] == category)
             and (not query or query in s["name"].lower() or query in s["summary"].lower())]
    return render_template("services.html", services=items, category=category, query=query,
                           categories=["All", "Repair", "Rental", "Fitting"])


@app.route("/services/<slug>")
def service_detail(slug):
    service = find_service(slug)
    if service is None:
        abort(404)
    related = [s for s in SERVICES if s["category"] == service["category"] and s["slug"] != slug][:3]
    return render_template("service.html", service=service, related=related)


@app.route("/routes")
def routes():
    return render_template("routes.html", routes=ROUTES)


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/book", methods=["GET", "POST"])
def book():
    errors, values = {}, {}
    if request.method == "POST":
        values = {k: request.form.get(k, "").strip()
                  for k in ("name", "email", "service", "day", "notes")}
        if len(values["name"]) < 2:
            errors["name"] = "Please enter your name."
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", values["email"]):
            errors["email"] = "Please enter a valid email address."
        if find_service(values["service"]) is None:
            errors["service"] = "Please choose a service."
        try:
            if date.fromisoformat(values["day"]) < date.today():
                errors["day"] = "Please choose a date from today onwards."
        except ValueError:
            errors["day"] = "Please choose a valid date."
        if not errors:
            code = "PT-" + secrets.token_hex(3).upper()
            BOOKINGS.append({**values, "code": code})
            return redirect(url_for("booked", code=code))
    return render_template("book.html", services=SERVICES, errors=errors, values=values,
                           preselect=request.args.get("service", ""), today=date.today().isoformat())


@app.route("/booked/<code>")
def booked(code):
    booking = next((b for b in BOOKINGS if b["code"] == code), None)
    if booking is None:
        abort(404)
    return render_template("booked.html", booking=booking, service=find_service(booking["service"]))


@app.route("/contact", methods=["GET", "POST"])
def contact():
    sent = False
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()
        sent = len(name) >= 2 and bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email)) and len(message) >= 10
        if not sent:
            return render_template("contact.html", sent=False,
                                   error="Please add your name, a valid email and a message of at least 10 characters.")
    return render_template("contact.html", sent=sent, error=None)


@app.errorhandler(404)
def not_found(_error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
