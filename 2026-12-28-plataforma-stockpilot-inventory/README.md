[🌐 Traducir al español](https://translate.google.com/translate?sl=en&tl=es&u=https://github.com/WilmerPrada/proyectos-python/blob/main/2026-12-28-plataforma-stockpilot-inventory/README.md)

# 📦 StockPilot — Inventory Platform

![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-database-003B57?logo=sqlite&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5-7952B3?logo=bootstrap&logoColor=white)

**Keywords:** python · flask · sqlite · inventory · crud · bootstrap · backend · full-stack

A short, professional **inventory management platform** built with **Python (Flask)** and a real **SQLite** database. Track products, suppliers and every stock movement, get low-stock alerts before you run out, and manage everything from a clean, responsive interface in English with an **ES/EN translator button** on every page. All sample data is fictional and original.

## ✨ Features

- **Dashboard** with live figures: products, units, stock value, low-stock alerts, suppliers and movements, plus reordering list and latest movements.
- **Products**: search by name/SKU/location, filter by category and stock status, create, view, edit and delete records with server-side validation.
- **Stock movements**: record stock in/out from each product page (never below zero); every change is stored and listed in a full history.
- **Suppliers**: list with product counts and lead times, and add new suppliers.
- **Help page**, custom **404**, confirmation messages, responsive **Bootstrap 5** design with its own ink/teal/amber identity, and an **ES/EN** button that translates the interface with vanilla JavaScript.

## 🗄️ Database schema (SQLite)

```text
suppliers        (id, name UNIQUE, contact, lead_days)
categories       (id, name UNIQUE, description)
products         (id, sku UNIQUE, name, category_id → categories.id,
                  supplier_id → suppliers.id, price, stock,
                  reorder_level, location, created_at)
stock_movements  (id, product_id → products.id, kind in/out/adjustment,
                  quantity, note, created_at)
```

The database (`stockpilot.db`) is created and seeded with fictional sample data on first run and is excluded from Git via `.gitignore`. Delete it to reset the demo.

## 📁 Structure

```text
app.py               Flask routes: dashboard, products CRUD, movements, suppliers, help, 404
db.py                SQLite schema, seed data and connection helper (sqlite3)
requirements.txt     Flask
templates/           base, dashboard, products, product detail/form,
                     suppliers, movements, help, 404
static/css/style.css Own identity on top of Bootstrap 5 (CDN)
static/js/i18n.js    ES/EN translator (English by default)
```

## ▶️ How to run

```bash
cd 2026-12-28-plataforma-stockpilot-inventory
pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5000` and use the navigation: Dashboard → Products → New product → record a stock movement.

## 🛠️ Technologies

Python · Flask · Jinja2 · SQLite (`sqlite3`) · Bootstrap 5 · HTML · CSS · JavaScript

---

## © Copyright

© 2026 Wilmer Prada. All rights reserved.
