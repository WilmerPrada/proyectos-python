[🌐 Traducir al español](https://translate.google.com/translate?sl=en&tl=es&u=https://github.com/WilmerPrada/proyectos-python/blob/main/2026-12-29-2-form-field-architecture-studio/README.md)

# 🏛️ Form & Field Architecture Studio

![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?logo=bootstrap&logoColor=white)
![Jinja2](https://img.shields.io/badge/Jinja2-templates-B41717)

**Keywords:** python · flask · jinja2 · bootstrap 5 · architecture portfolio · responsive design · bilingual es/en · server-side validation

A complete, fictional architecture-studio website built with **Python (Flask)** as a practice and showcase project. The studio, its team and all nine projects are invented. The site is in English by default, with a visible **ES/EN button** in the navigation of every page that translates the page into Spanish with custom JavaScript.

> Part of [proyectos-python](https://github.com/WilmerPrada/proyectos-python) by **Wilmer Prada — Python Developer · Backend & Full Stack · Madrid**. See the visual showcase in [disenos-web](https://github.com/WilmerPrada/disenos-web).

## ✨ What it includes

- **Home** — hero with a pure-CSS arch scene (no external images), animated counters, three featured projects, services and a four-step process.
- **Projects** — catalogue of 9 fictional buildings with **server-side category filtering and search** in Python (Residential, Cultural, Workplace, Landscape).
- **Project detail pages** — one route per project (`/projects/<slug>`) with a fact sheet (category, location, year, floor area, status, materials) and related projects.
- **Studio** — team cards, principles and process.
- **Services** — three service lines plus a stage-by-stage engagement table.
- **Contact** — consultation form with **server-side validation** (name, email, project type, optional budget, message) and a generated confirmation code; nothing is stored or sent.
- **Custom 404** page.
- **ES/EN translator** on every page (text and placeholders, persisted in `localStorage`).
- Responsive, accessible design: skip link, focus outlines, aria labels, `prefers-reduced-motion` support, meta description and emoji favicon.

**Palette:** charcoal slate, limestone, clay and sage, with a serif display typeface for headings.

## 🧰 Technologies

- **Python** with **Flask** and **Jinja2** templates (routes, in-memory data, form validation)
- **Bootstrap 5** (official CDN) for layout and components
- Custom **CSS** with its own identity (CSS-drawn artwork, no image files)
- Vanilla **JavaScript** (ES/EN translator, animated counters)

## 📂 Structure

```text
2026-12-29-2-form-field-architecture-studio/
├── app.py                  # Flask app: data, routes, validation
├── requirements.txt
├── README.md
├── templates/
│   ├── base.html           # Common layout, navigation, ES/EN button, footer
│   ├── _project_card.html  # Reusable project card
│   ├── home.html
│   ├── projects.html
│   ├── project_detail.html
│   ├── studio.html
│   ├── services.html
│   ├── contact.html
│   └── 404.html
└── static/
    ├── css/style.css
    └── js/
        ├── i18n.js         # ES/EN translator
        └── main.js         # Animated counters
```

## ▶️ How to run

```bash
cd 2026-12-29-2-form-field-architecture-studio
pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5000` and navigate with the menu. Try the category filters on **Projects**, open a project detail, and send the consultation form to see the confirmation code.

## © Copyright

© 2026 Wilmer Prada. All rights reserved.
