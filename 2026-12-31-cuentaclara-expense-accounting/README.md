# ◐ CuentaClara — Expense Accounting

**Wilmer Prada · Python Developer · Backend & Full Stack · Madrid, Spain**

**▶ Live demo:** https://wilmerprada.github.io/cuentaclara/

A complete, original personal-finance app built with **Python, Flask, SQLite and Jinja2**. Track income and expenses with cent-level precision, manage monthly budgets by category, and see the month's financial health on a live dashboard.

## ✨ Features

- Monthly dashboard with income, expenses, balance and savings rate calculated server-side
- Create, edit and delete transactions with full server-side validation
- Amounts stored as integer cents (`Decimal`) — no floating-point errors
- Search and filters by type, category and month
- Monthly category budgets with progress bars and over-budget warnings
- Expense breakdown by category with share of total
- CSV export and a JSON summary at `/api/summary`
- Fictional sample data, responsive design and a custom 404 page
- SQLite database with 3 related tables: `categories`, `transactions`, `budgets`
- Automated tests with `pytest`, verified in GitHub Actions

## ▶️ Run it

```bash
cd 2026-12-31-cuentaclara-expense-accounting
pip install -r requirements.txt
python app.py
# Open http://127.0.0.1:5000
```

## 🧪 Verify

```bash
python -m pytest -q
```

All names and data are fictional and original.

© 2026 Wilmer Prada. All rights reserved.
