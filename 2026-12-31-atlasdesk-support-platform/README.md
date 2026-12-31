[🌐 Traducir al español](https://translate.google.com/translate?sl=en&tl=es&u=https://github.com/WilmerPrada/proyectos-python/blob/main/2026-12-31-atlasdesk-support-platform/README.md)

# ◆ AtlasDesk — Support Ticket Platform

**Python Developer · Backend & Full Stack · Madrid, Spain**

A complete, fictional help-desk platform built with **Python, Flask, SQLite, Jinja2 and Bootstrap 5**. It shows real backend logic: a live dashboard, a searchable ticket queue, server-side validation, priority-based SLA calculation, agent assignment, status updates and threaded replies.

## ✨ Features

- Dashboard with live totals, open / in-progress counts and overdue-SLA detection
- Ticket queue with search plus status and priority filters (server-side)
- Create tickets with full server-side validation and confirmation code (`AT-XXXXXX`)
- SLA due date calculated from priority: Critical 4 h · High 8 h · Medium 24 h · Low 72 h
- Ticket detail with agent, requester, status workflow and reply thread
- Help & SLA page and a custom 404
- English interface with an **ES/EN toggle button**, responsive design, dark navy / teal / amber palette
- SQLite schema with 3 related tables: `agents`, `tickets`, `comments`
- Automated tests with `pytest`

## ▶️ Run it

```bash
cd 2026-12-31-atlasdesk-support-platform
pip install -r requirements.txt
python app.py
# open http://127.0.0.1:5000
pytest -q
```

All names, tickets and data are fictional and original.

---

© Wilmer Prada. All rights reserved.
