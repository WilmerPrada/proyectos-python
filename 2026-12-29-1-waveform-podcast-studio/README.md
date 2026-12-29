# 🎙️ Waveform Podcast Studio

A bold, bilingual (**Spanish / English**) podcast website built with **Python + Flask**, **Bootstrap 5** and custom **CSS**. Fluid, fully responsive design with oversized display typography (Anton), animated waveforms, gradient episode artwork and scroll-reveal motion.

> Stories you can hear. Ideas that resonate.

## ✨ Features

- **Multi-page Flask app** — Home, Episodes, Episode detail, Hosts, About, Contact and a custom 404 page.
- **ES / EN language switcher** stored in the session; every page, episode and form is translated.
- **Episode catalogue** with live search and category filtering (Technology, Culture, Business, Science, Design).
- **Episode detail pages** with show notes, guest info, related episodes and a simulated audio player with progress bar (vanilla JavaScript).
- **Contact form** with server-side validation and flash messages in the selected language.
- **Fluid responsive design** — `clamp()` typography, Bootstrap grid, glassmorphism navbar, marquee ticker, animated gradient orbs and `prefers-reduced-motion` support.
- **Eye-catching lettering** — Anton display font with gradient-clipped mega headlines and Space Grotesk for body text.

## 🧱 Tech stack

| Layer | Technology |
|---|---|
| Backend | Python 3, Flask 3 |
| Templates | Jinja2 |
| Frontend | Bootstrap 5.3, Bootstrap Icons, custom CSS, vanilla JavaScript |
| Fonts | Google Fonts — Anton + Space Grotesk |
| Production server | Gunicorn |

## 📁 Project structure

```text
2026-12-29-1-waveform-podcast-studio/
├── app.py                  # Flask app: routes, ES/EN texts, episode & host data
├── requirements.txt
├── README.md
├── static/
│   ├── css/style.css       # Fluid design system, animations, responsive rules
│   └── js/main.js          # Scroll reveal + simulated player
└── templates/
    ├── base.html           # Layout, navbar, language switcher, footer
    ├── index.html          # Hero, featured episode, latest episodes
    ├── episodes.html       # Searchable / filterable catalogue
    ├── episode.html        # Detail, player UI, show notes, related
    ├── hosts.html
    ├── about.html
    ├── contact.html
    └── 404.html
```

## 🚀 Run it locally

```bash
cd 2026-12-29-1-waveform-podcast-studio
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Then open <http://127.0.0.1:5000> in your browser. Use the **ES / EN** switch in the navbar to change language.

Production:

```bash
gunicorn app:app
```

## 🔗 Links

- Repository: <https://github.com/WilmerPrada/proyectos-python>
- Author portfolio: <https://wilmerprada.github.io>

## 👤 Author

**Wilmer Prada** — Python Developer, Backend & Full Stack, based in Madrid.

## © Copyright

Copyright © 2026 Wilmer Prada. All rights reserved.


## ▶️ Live demo

**[Open the live demo](https://wilmerprada.github.io/proyectos-web/2026-12-29-1-waveform-podcast-studio/)** — an executable HTML/CSS/JavaScript version of this design, published with GitHub Pages from the [proyectos-web](https://github.com/WilmerPrada/proyectos-web/tree/main/2026-12-29-1-waveform-podcast-studio) repository. It replicates the fluid responsive layout and striking display lettering, with episode search and filtering, show notes, a simulated player, hosts, contact form validation and an ES/EN toggle.
