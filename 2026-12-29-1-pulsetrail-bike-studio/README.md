[🌐 Traducir al español](https://translate.google.com/translate?sl=en&tl=es&u=https://github.com/WilmerPrada/proyectos-python/blob/main/2026-12-29-1-pulsetrail-bike-studio/README.md)

# 🚲 PulseTrail Bike Studio

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?logo=bootstrap&logoColor=white)
![Responsive](https://img.shields.io/badge/Responsive-Yes-167a72)

A complete, fictional **bike repair, rental and fitting studio** built with **Python + Flask** and **Bootstrap 5**, by [Wilmer Prada](https://github.com/WilmerPrada) — Python Developer · Backend & Full Stack · Madrid.

The design uses an **asphalt ink, burnt orange, teal and cream** palette, a CSS-drawn bicycle hero with floating badges, reveal-on-scroll cards and a working **ES/EN translator button** in the navigation of every page (English by default).

## ✨ Features

- **Home** — hero, animated-style stats, featured services and favourite routes
- **Services catalogue** — 9 services with **category filter and text search** (server-side)
- **Service detail pages** — what is included, price, duration and related services
- **Routes gallery** — 4 ride ideas linked to the right rental
- **About** — studio story and how it works
- **Booking form** — server-side validation (name, email, service, date not in the past) with a **confirmation code**
- **Contact form** — validated, with success and error states
- **Custom 404**, skip link, focus states, reduced-motion support and a fully responsive layout

## 🧰 Technologies

`Python` · `Flask` · `Jinja2` · `Bootstrap 5` · `HTML5` · `CSS3` · `JavaScript` · keywords: python, flask, bootstrap, bike-shop, booking-form, responsive-design, portfolio

## 🗂️ Structure

```text
2026-12-29-1-pulsetrail-bike-studio/
├── app.py                  # Flask app: data, routes, validation, booking codes
├── requirements.txt
├── templates/              # base, index, services, service, routes, about,
│                           # book, booked, contact, 404, _card
└── static/
    ├── css/style.css       # custom palette and components on top of Bootstrap
    └── js/app.js           # ES/EN translator + reveal-on-scroll
```

## ▶️ How to run

```bash
cd 2026-12-29-1-pulsetrail-bike-studio
pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5000` and navigate with the menu. Try `/services?category=Rental`, book a service to get a confirmation code, and use the **ES / EN** button to translate any page.

## 🧭 More work

- 🐍 [proyectos-python](https://github.com/WilmerPrada/proyectos-python) — all Python projects
- 🎨 [disenos-web](https://github.com/WilmerPrada/disenos-web) — visual showcase of all designs
- 👤 [GitHub profile](https://github.com/WilmerPrada)

> All content is fictional and original, created as practice and as a design showcase. No personal data, brands or secrets.

---

## © Copyright

© 2026 Wilmer Prada. All rights reserved.
