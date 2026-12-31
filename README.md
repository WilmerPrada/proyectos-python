[🌐 Traducir al español](https://translate.google.com/translate?sl=en&tl=es&u=https://github.com/WilmerPrada/proyectos-python/blob/main/README.md)

# 🐍 Python Projects — Wilmer Prada

**Python Developer · Backend & Full Stack · Madrid, Spain**

My main repository. Complete, professional applications and platforms built with **Python**: Flask and FastAPI, APIs, SQLite and databases, server-side logic and automation. Each project has its own folder, several linked pages, a responsive Bootstrap design and real functionality: forms that process data, filters, calculators, record management and custom error pages. All content is fictional and original. Sites are in English with an ES/EN button to translate each page into Spanish.

## 📂 Projects

| Date | Project | Topic | Technologies | What it includes |
|---|---|---|---|---|
| 2026-12-31 | [CuentaClara — Expense Accounting](2026-12-31-cuentaclara-expense-accounting/) | Personal finance & expense tracking | Python · Flask · SQLite · Jinja2 · pytest · GitHub Actions | Monthly dashboard, income/expense CRUD in exact cents, category budgets, filters, CSV export, JSON API and automated tests |
| 2026-12-31 | [AtlasDesk — Support Ticket Platform](2026-12-31-atlasdesk-support-platform/) | Support ticket platform with database | Python · Flask · SQLite · Jinja2 · Bootstrap 5 · CSS · JS | Professional help-desk platform: dashboard with live figures and overdue-SLA detection, ticket queue with search and status/priority filters, ticket creation with server-side validation and confirmation code, priority-based SLA calculation (Critical 4 h to Low 72 h), agent assignment, status workflow and reply threads, stored in SQLite (3 related tables: agents, tickets, comments), help and custom 404, plus pytest tests. Dark navy, teal and amber palette, with an ES/EN translator button |
| 2026-12-29 | [LearnTrack Academy — Courses & Students Platform](2026-12-29-plataforma-learntrack-academy/) | Courses & students platform with database | Python · Flask · SQLite · Jinja2 · Bootstrap 5 · CSS · JS | Short professional platform: dashboard with live figures, course CRUD with search and category/level filters, course detail with roster, student registry with unique-email validation, enrollments with status filter and automatic waitlisting when a course is full, stored in SQLite (3 related tables: courses, students, enrollments), help and custom 404. Indigo, violet and amber palette, with an ES/EN translator button |
| 2026-12-29 | [Tidepool Marine Aquarium](2026-12-29-3-tidepool-marine-aquarium/) | Marine aquarium | Python · Flask · Jinja2 · Bootstrap 5 · CSS · JS | Catalogue of 9 fictional habitats in three zones with server-side zone filter and search, habitat detail pages with fact sheets and related habitats, events table, conservation page, timed-entry ticket booking with server-side validation, live price estimate, server-calculated total and confirmation code, and custom 404. Deep navy, teal, aqua, sand and coral palette, with an ES/EN translator button |
| 2026-12-29 | [Form & Field Architecture Studio](2026-12-29-2-form-field-architecture-studio/) | Architecture studio portfolio | Python · Flask · Jinja2 · Bootstrap 5 · CSS · JS | Catalogue of 9 fictional buildings with server-side category filter and search, project detail pages with fact sheets and related work, studio team, services table, consultation form with server-side validation and confirmation code, and custom 404. Charcoal slate, limestone, clay and sage palette, with an ES/EN translator button |
| 2026-12-29 | [PulseTrail Bike Studio](2026-12-29-1-pulsetrail-bike-studio/) | Bike repair, rental & fitting studio | Python · Flask · Jinja2 · Bootstrap 5 · CSS · JS | Catalogue of 9 services with category filter and search, service detail pages, routes gallery, about, booking form with server-side validation and confirmation code, contact and custom 404. Asphalt ink, burnt orange, teal and cream palette, with an ES/EN translator button |
| 2026-12-29 | [Velora — Animated Fintech Design](2026-12-29-fintech-animado/) | Fintech design with motion | Python · Flask · Jinja2 · Bootstrap 5 · CSS · JS | Original fictional fintech: large hero with CSS phone, floating cards, reveal-on-scroll, animated counters, hover tilt, currency ticker and converter demo, features, pricing with yearly toggle, about, an English “About this design” page, validated contact and custom 404. Ink, violet, coral and mint palette, with an ES/EN translator button |
| 2026-12-29 | [Waveform — Podcast Studio](2026-12-29-1-waveform-podcast-studio/) | Podcast / Media | Flask, Bootstrap 5, CSS, JavaScript | Bilingual ES/EN multi-page podcast site: searchable episode catalogue, episode detail with simulated player, hosts, about and validated contact form; fluid responsive design with oversized display typography and animated waveforms. |
| 2026-12-28 | [StockPilot — Inventory Platform](2026-12-28-plataforma-stockpilot-inventory/) | Inventory platform with database | Python · Flask · SQLite · Jinja2 · Bootstrap 5 · CSS · JS | Short professional platform: dashboard with live figures, product CRUD with search and category/status filters, suppliers, stock in/out movements recorded in SQLite (4 related tables: suppliers, categories, products, stock_movements), low-stock alerts, help and custom 404. Ink, teal and amber palette, with an ES/EN translator button |
| 2026-12-28 | [Chapter & Ember Bookshop](2026-12-28-3-chapter-and-ember-bookshop/) | Independent bookshop | Python · Flask · Jinja2 · Bootstrap 5 · CSS · JS | Catalogue of 9 fictional books with CSS covers, genre filter and search, book detail pages with stock and related titles, events, about, click-and-collect reservation form with confirmation code, contact and custom 404. Burgundy, parchment and brass palette, with an ES/EN translator button |
| 2026-12-28 | [Northlight Dental Studio](2026-12-28-2-northlight-dental-studio/) | Dental clinic | Python · Flask · Jinja2 · Bootstrap 5 · CSS · JS | Treatment catalogue of 9 treatments with category filter, detail pages with step-by-step process, team, appointment form with server-side validation and confirmation code, contact and custom 404. Deep teal, mint, warm sand and coral palette, with an ES/EN translator button |
| 2026-12-28 | [Aurora Language Academy](2026-12-28-1-aurora-language-academy/) | Language academy | Python · Flask · Jinja2 · Bootstrap 5 · CSS · JS | Course catalogue with language filter, course detail pages, teachers, enrollment form with confirmation code, contact and custom 404. Violet, coral, amber and cream palette, with an ES/EN translator button |
| 2026-12-27 | [Restaurante Brasa Verde](2026-12-27-2-restaurante-brasa-verde/) | Restaurant | Python · Flask · Jinja2 · CSS · JS | Menu with category filter, working reservation with confirmation and code, about, contact and custom 404. Forest green, cream and terracotta palette |
| 2026-12-27 | [Inmobiliaria Horizonte](2026-12-27-3-inmobiliaria-horizonte/) | Real estate | Python · FastAPI · Jinja2 · CSS · JS | Catalogue of 9 homes with filters, detail page, mortgage calculator, working contact and custom 404. Navy and sky-blue palette |

## ▶️ How to run a project

```bash
cd 2026-12-28-plataforma-stockpilot-inventory   # or the project folder
pip install -r requirements.txt
python app.py        # Flask (Chapter & Ember, Northlight, Aurora, Brasa Verde)
# uvicorn main:app --reload   # FastAPI (Horizonte)
```

Then open the local address shown in the terminal (usually `http://127.0.0.1:5000` for Flask or `http://127.0.0.1:8000` for FastAPI) and navigate between pages with the menu.

## 🧭 More work

- 🎨 [disenos-web](https://github.com/WilmerPrada/disenos-web) — visual showcase of all designs
- 🌐 [proyectos-web](https://github.com/WilmerPrada/proyectos-web) — complete HTML, CSS and JavaScript sites
- 📅 [proyectos-web-diarios](https://github.com/WilmerPrada/proyectos-web-diarios) — daily project archive
- 👤 [GitHub profile](https://github.com/WilmerPrada)

---

## © Copyright

© 2026 Wilmer Prada. All rights reserved.
