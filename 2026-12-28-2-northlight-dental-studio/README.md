[🌐 Traducir al español](https://translate.google.com/translate?sl=en&tl=es&u=https://github.com/WilmerPrada/proyectos-python/blob/main/2026-12-28-2-northlight-dental-studio/README.md)

# 🦷 Northlight Dental Studio

A complete, fictional dental clinic website built with **Python (Flask)** as a professional practice project by **Wilmer Prada — Python Developer · Backend & Full Stack · Madrid, Spain**.

The site is in English, with a visible **ES/EN button** in the navigation of every page that translates the whole page into Spanish with custom JavaScript. All content is original and fictional: no real patients, prices are illustrative and appointments are kept only in memory while the server runs.

## ✨ What it includes

- **Home** — hero with CSS artwork, animated counters, featured treatments, how a visit works and a team preview.
- **Treatments** — catalogue of 9 treatments with server-side category filtering (preventive, restorative, aesthetic, orthodontics).
- **Treatment detail** — description, step-by-step process, price/duration summary and related treatments.
- **Team** — fictional clinicians and the studio's way of working.
- **Book a visit** — a real Flask form with server-side validation (name, treatment, future date, time slot) that issues a confirmation code such as `ND-XXXXXX`.
- **Contact** and a custom **404** page.
- **ES/EN translator** — every page switches between English and Spanish, including form placeholders, and remembers the choice.
- Responsive, accessible design: skip link, focus states, reduced-motion support and semantic landmarks.

## 🛠️ Technologies

- **Python 3** — application logic, routing, validation and in-memory data
- **Flask** — web framework and **Jinja2** templates
- **Bootstrap 5** (official CDN) — layout grid and components
- Custom **CSS** — deep teal, mint, warm sand and coral identity
- Vanilla **JavaScript** — ES/EN translator and animated counters

## 📂 Structure

```text
2026-12-28-2-northlight-dental-studio/
├── app.py               # Flask app: data, routes, form validation
├── requirements.txt
├── templates/
│   ├── base.html        # shared layout, navigation, ES/EN button, footer
│   ├── _card.html       # reusable treatment card
│   ├── index.html       # home
│   ├── treatments.html  # catalogue with category filter
│   ├── treatment.html   # treatment detail
│   ├── team.html
│   ├── book.html        # appointment form
│   ├── booked.html      # confirmation with code
│   ├── contact.html
│   └── 404.html
└── static/
    ├── css/style.css
    └── js/app.js        # ES/EN translator + counters
```

## ▶️ How to run it

```bash
cd 2026-12-28-2-northlight-dental-studio
pip install -r requirements.txt
python app.py
```

Then open <http://127.0.0.1:5000> and navigate with the menu. Try the treatment filters, book a visit to get a confirmation code, and use the **ES** button to see the whole site in Spanish.

---

## © Copyright

© 2026 Wilmer Prada. All rights reserved.
