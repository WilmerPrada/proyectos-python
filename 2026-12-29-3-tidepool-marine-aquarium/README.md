[🌐 Traducir al español](https://translate.google.com/translate?sl=en&tl=es&u=https://github.com/WilmerPrada/proyectos-python/blob/main/2026-12-29-3-tidepool-marine-aquarium/README.md)

# 🐠 Tidepool Marine Aquarium

![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?logo=bootstrap&logoColor=white)
![Jinja2](https://img.shields.io/badge/Jinja2-templates-B41717)

**Keywords:** python · flask · jinja2 · bootstrap 5 · aquarium · ticket booking · responsive design · bilingual es/en · server-side validation

A complete, fictional marine-aquarium website built with **Python (Flask)** as a practice and showcase project. The aquarium, its animals, events and prices are invented. The site is in English by default, with a visible **ES/EN button** in the navigation of every page that translates the page into Spanish with custom JavaScript.

> Part of [proyectos-python](https://github.com/WilmerPrada/proyectos-python) by **Wilmer Prada — Python Developer · Backend & Full Stack · Madrid**. See the visual showcase in [disenos-web](https://github.com/WilmerPrada/disenos-web).

## ✨ What it includes

- **Home** — animated bubble hero with a CSS wave, animated counters (habitats, species, rescued animals), three featured habitats, a "perfect visit" itinerary and a ticket price card.
- **Exhibits** — catalogue of 9 fictional habitats across three zones (Open Ocean, Coral Reef, Rivers & Wetlands) with **server-side zone filtering and search** in Python, plus an empty state.
- **Exhibit detail pages** — one route per habitat (`/exhibits/<slug>`) with a fact sheet (zone, species, water volume, temperature, suggested time) and related habitats from the same zone.
- **Events** — weekly events table (diver talks, quiet hour, after-dark nights) plus schools, birthdays and late-night cards.
- **Conservation** — rescue, coral propagation and beach clean-ups, with a transparent "where each ticket goes" split.
- **Tickets & visit** — timed-entry booking form with **server-side validation** (name, email, future date, entry slot, ticket counts), a live JavaScript price estimate, a server-calculated total and a generated confirmation code; nothing is stored or charged.
- **Custom 404** page.
- **ES/EN translator** on every page (text and placeholders, persisted in `localStorage`).
- Responsive, accessible design: skip link, focus outlines, aria labels, `prefers-reduced-motion` support, meta description and emoji favicon.

**Palette:** deep navy, teal, aqua, warm sand and coral, with CSS-drawn bubbles and wave dividers (no image files).

## 🧰 Technologies

- **Python** with **Flask** and **Jinja2** templates (routes, in-memory data, form validation, price calculation)
- **Bootstrap 5** (official CDN) for layout and components
- Custom **CSS** with its own identity (bubble animations, wave dividers, zone-coloured cards)
- Vanilla **JavaScript** (ES/EN translator, animated counters, live ticket total)

## 📂 Structure

```text
2026-12-29-3-tidepool-marine-aquarium/
├── app.py                  # Flask app: data, routes, validation
├── requirements.txt
├── README.md
├── templates/
│   ├── base.html           # Common layout, navigation, ES/EN button, footer
│   ├── _exhibit_card.html  # Reusable exhibit card
│   ├── home.html
│   ├── exhibits.html
│   ├── exhibit_detail.html
│   ├── events.html
│   ├── conservation.html
│   ├── visit.html          # Ticket booking form + confirmation
│   └── 404.html
└── static/
    ├── css/style.css
    └── js/
        ├── i18n.js         # ES/EN translator
        └── main.js         # Counters + live ticket total
```

## ▶️ How to run

```bash
cd 2026-12-29-3-tidepool-marine-aquarium
pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5000` and navigate between pages with the menu. Try filtering the exhibits by zone, searching for "shark", and booking tickets on the visit page.

## 🔗 Routes

| Route | Page |
|---|---|
| `/` | Home |
| `/exhibits` | Exhibit catalogue (`?zone=` and `?q=` filters) |
| `/exhibits/<slug>` | Exhibit detail |
| `/events` | Events |
| `/conservation` | Conservation |
| `/visit` | Tickets & visit (GET form, POST booking) |

---

© 2026 Wilmer Prada. All rights reserved.
