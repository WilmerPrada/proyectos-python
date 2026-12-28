[🌐 Traducir al español](https://translate.google.com/translate?sl=en&tl=es&u=https://github.com/WilmerPrada/proyectos-python/blob/main/2026-12-28-1-aurora-language-academy/README.md)

# 🌅 Aurora Language Academy

A complete, fictional language-academy website built with **Python and Flask** as a daily design and development practice project. Every course, teacher, price and address is invented.

The site is in English by default and includes a visible **ES/EN button** in the navigation of every page that translates the whole page between English and Spanish with custom JavaScript.

## ✨ Features

- **Home** with a violet-and-coral hero, speech-bubble cards, animated counters, featured courses and a three-step method section.
- **Courses** catalogue of 6 courses in 5 languages with a client-side language filter.
- **Course detail pages** generated from in-memory Python data, with schedule, level, price and related courses.
- **About us** page with the academy's values and teacher profiles.
- **Enrollment form** processed by Flask: validates the input, stores the enrollment in memory and returns a confirmation with an enrollment code. Course pages pre-select the course in the form.
- **Contact page** with a working demo form and success/error states.
- **Custom 404 page**, responsive layout and basic accessibility (labels, focus styles, reduced-motion support).

## 🛠️ Technologies

- Python 3 · Flask · Jinja2 templates
- Bootstrap 5 (official CDN) for layout and components
- Custom CSS for the violet, coral, amber and cream identity
- Vanilla JavaScript for the ES/EN translator, course filter and counters

## 📂 Structure

```text
2026-12-28-1-aurora-language-academy/
├── app.py               # Flask app: data, routes, forms, 404 handler
├── requirements.txt
├── templates/           # base, home, courses, course detail, about,
│                        # enroll, contact, 404 and a course-card partial
└── static/
    ├── css/style.css    # Custom identity on top of Bootstrap 5
    └── js/app.js        # ES/EN translator, filter, counters
```

## ▶️ How to run it

```bash
cd 2026-12-28-1-aurora-language-academy
pip install -r requirements.txt
python app.py
```

Then open <http://127.0.0.1:5000> and navigate with the menu. Use the **ES** button in the navigation to see the whole site in Spanish.

---

© 2026 Wilmer Prada. All rights reserved.
