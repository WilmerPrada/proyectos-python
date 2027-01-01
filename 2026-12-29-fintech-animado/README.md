[🌐 Traducir al español](https://translate.google.com/translate?sl=en&tl=es&u=https://github.com/WilmerPrada/proyectos-python/blob/main/2026-12-29-fintech-animado/README.md)

# ◆ Velora — Animated Fintech Design

**Python Developer · Backend & Full Stack · Madrid, Spain**

A complete, original and fictional fintech website by **Wilmer Prada**: a large hero with a CSS-drawn phone, floating cards, smooth scroll animations, clean sections and rounded buttons — the visual language of modern fintech, with an invented brand, palette, copy and figures. No real brand, logo, text or code was copied. The site is in English with an **ES/EN button** that translates the whole interface into Spanish.

## ▶ Live demo

https://wilmerprada.github.io/proyectos-web/demos/2026-12-29-fintech-animado/

## ✨ About this design

- **Concept:** Velora is a calm, confident money app for travellers and everyday savers. Ink, violet, coral and mint on soft off-white; oversized display typography and generous white space.
- **Style:** pill-shaped buttons, gradient orbs, a phone mockup drawn in pure CSS, floating exchange-rate and card-status chips, and a metal payment card. No external images — every visual is CSS.
- **Motion:** reveal-on-scroll sections (IntersectionObserver), animated counters, gentle 3D hover tilt on cards, floating chips on a slow keyframe loop, an infinite currency ticker (marquee) and a mini chart whose bars grow on load. All motion respects `prefers-reduced-motion`.
- **Interactivity:** live currency-converter demo with fictional rates, monthly/yearly pricing toggle, ES/EN language button and a validated contact form processed by Flask.
- **Pages:** home, features, pricing, about, **About this design** (`/design`, explaining the concept, style, animation, structure and technologies in English), contact and a custom 404.

## 🛠️ Technologies

Python · Flask · Jinja2 · Bootstrap 5 · custom CSS · vanilla JavaScript

## 📂 Folder structure

```text
2026-12-29-fintech-animado/
├── app.py
├── requirements.txt
├── README.md
├── templates/
│   ├── base.html      # layout, nav, ES/EN button, footer
│   ├── index.html     # animated hero, ticker, converter
│   ├── features.html
│   ├── pricing.html
│   ├── about.html
│   ├── design.html    # About this design (in English)
│   ├── contact.html
│   └── 404.html
└── static/
    ├── css/style.css  # identity, layout and animations
    ├── js/app.js      # reveal, counters, tilt, converter, i18n
    └── img/           # CSS-drawn visuals (no external images)
```

## ▶️ How to run

```bash
cd 2026-12-29-fintech-animado
pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5000` and navigate with the menu.

## 🧭 More work

- 🐍 [proyectos-python](https://github.com/WilmerPrada/proyectos-python) — all Python projects
- 🎨 [disenos-web](https://github.com/WilmerPrada/disenos-web) — visual showcase
- 👤 [GitHub profile](https://github.com/WilmerPrada)

---

© 2026 Wilmer Prada. All rights reserved.
