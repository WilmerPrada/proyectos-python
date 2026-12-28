[🌐 Traducir al español](https://translate.google.com/translate?sl=en&tl=es&u=https://github.com/WilmerPrada/proyectos-python/blob/main/2026-12-28-3-chapter-and-ember-bookshop/README.md)

# 📚 Chapter & Ember — Independent Bookshop

A complete, fictional bookshop website built with **Python (Flask)**, Jinja2 templates and **Bootstrap 5**, with a custom burgundy, parchment and brass identity. The site is in English by default and every page has an **ES/EN button** in the navigation that translates it into Spanish with custom JavaScript.

> All books, authors, events and details are original and fictional, created as practice and as a professional showcase.

## ✨ Features

- **Home** — hero with a CSS bookshelf scene, animated counters, featured books, genre tiles, events preview and a reservation call to action.
- **Catalogue** — 9 fictional books with CSS-drawn covers; filter by genre (fiction, mystery, fantasy, poetry, history, children) and search by title or author, processed on the server.
- **Book detail pages** — cover, rating, pages, stock level, price and related books.
- **Events** — poetry nights, reading clubs and story corners, plus reading-room hire.
- **About** — the shop's story, values and visitor information.
- **Reserve a book** — click-and-collect form with server-side validation and a confirmation page with a reservation code (stored in memory).
- **Contact** — validated form with a success message.
- **Custom 404** page, responsive layout, skip link and basic accessibility.
- **ES/EN translator** — custom JavaScript using `data-en` / `data-es` attributes, remembering the chosen language.

## 🗂️ Structure

```
2026-12-28-3-chapter-and-ember-bookshop/
├── app.py                  # Flask app: routes, in-memory catalogue, forms
├── requirements.txt
├── README.md
├── templates/
│   ├── base.html           # shared layout, navigation, ES/EN button, footer
│   ├── _book_card.html     # reusable book card
│   ├── index.html          # home
│   ├── catalogue.html      # catalogue with filter and search
│   ├── book.html           # book detail
│   ├── events.html
│   ├── about.html
│   ├── reserve.html        # reservation form
│   ├── reserved.html       # confirmation with code
│   ├── contact.html
│   └── 404.html
└── static/
    ├── css/style.css       # custom identity on top of Bootstrap 5
    └── js/app.js           # ES/EN translator and animated counters
```

## 🛠️ Technologies

- Python 3 · Flask · Jinja2
- Bootstrap 5 (official CDN) combined with custom CSS
- Vanilla JavaScript (ES/EN translator, counters)
- In-memory data (no database needed for this demo)

## ▶️ How to run it

```bash
cd 2026-12-28-3-chapter-and-ember-bookshop
pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5000` in your browser and navigate between pages with the menu. Use the **ES** button in the navigation to translate any page into Spanish.

---

## © Copyright

© 2026 Wilmer Prada. All rights reserved.
