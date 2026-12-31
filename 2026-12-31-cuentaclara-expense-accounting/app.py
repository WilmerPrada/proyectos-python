"""CuentaClara — expense accounting with Flask and SQLite.

Author: Wilmer Prada, Python Developer, Madrid.
Amounts are stored as integer cents to avoid floating-point errors.
All sample data is fictional.
"""
import csv
import io
import os
import re
import sqlite3
from datetime import date
from decimal import Decimal, InvalidOperation

from flask import Flask, Response, abort, g, jsonify, redirect, render_template, request, url_for
from jinja2 import DictLoader

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CATEGORIES = [
    ("Salary", "income", "#0f766e"), ("Freelance", "income", "#15803d"),
    ("Other income", "income", "#65a30d"), ("Housing", "expense", "#7c3aed"),
    ("Food", "expense", "#ea580c"), ("Transport", "expense", "#0284c7"),
    ("Health", "expense", "#db2777"), ("Leisure", "expense", "#d97706"),
    ("Utilities", "expense", "#475569"), ("Education", "expense", "#4f46e5"),
]
SEED = [
    ("December salary", "Salary", "income", 245000, 1, "Bank transfer"),
    ("Freelance project", "Freelance", "income", 42000, 12, "Bank transfer"),
    ("Rent", "Housing", "expense", 95000, 2, "Direct debit"),
    ("Weekly groceries", "Food", "expense", 8640, 5, "Card"),
    ("Transport pass", "Transport", "expense", 5500, 3, "Card"),
    ("Fibre and mobile", "Utilities", "expense", 4990, 8, "Direct debit"),
    ("Dinner with friends", "Leisure", "expense", 3850, 14, "Card"),
    ("Python course", "Education", "expense", 7900, 18, "Card"),
    ("Pharmacy", "Health", "expense", 2345, 20, "Card"),
]
SEED_BUDGETS = {"Housing": 100000, "Food": 40000, "Transport": 8000,
                "Leisure": 15000, "Utilities": 12000, "Education": 10000}
PAYMENT_METHODS = ("Card", "Bank transfer", "Direct debit", "Cash")


def euros(cents):
    sign = "-" if cents < 0 else ""
    cents = abs(int(cents))
    return f"{sign}€{cents // 100:,}.{cents % 100:02d}"


def parse_amount(raw):
    """Convert '12.50' or '12,50' to positive integer cents."""
    text = (raw or "").strip().replace("€", "").replace(" ", "")
    if not re.fullmatch(r"\d+([.,]\d{1,2})?", text):
        raise ValueError("Enter a valid amount, for example 24.90.")
    try:
        cents = int((Decimal(text.replace(",", ".")) * 100).to_integral_value())
    except InvalidOperation:
        raise ValueError("Enter a valid amount, for example 24.90.")
    if cents <= 0 or cents > 100_000_000:
        raise ValueError("The amount must be between €0.01 and €1,000,000.")
    return cents


def valid_month(raw):
    if raw and re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", raw):
        return raw
    return date.today().strftime("%Y-%m")


TEMPLATES = {
"base.html": """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{% block title %}CuentaClara{% endblock %}</title><style>
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,'Segoe UI',sans-serif;background:#f4f6f3;color:#17211b}
a{color:#0f766e;text-decoration:none;font-weight:600}header{background:#10231c;color:#fff;padding:18px 5vw;display:flex;gap:28px;align-items:center;flex-wrap:wrap}
.logo{font-size:28px;font-weight:850;color:#fff}.logo span{color:#5eead4}nav{display:flex;gap:18px;flex-wrap:wrap}nav a{color:#d7e8df}
.btn{background:#0f766e;color:#fff;border:0;border-radius:10px;padding:11px 18px;font-weight:750;cursor:pointer;display:inline-block}.btn.light{background:#e7efea;color:#173b31}
main{max-width:1180px;margin:auto;padding:34px 5vw 60px}h1{font-size:clamp(32px,5vw,54px);margin:0 0 8px;letter-spacing:-1.5px}.sub{color:#5c6b62;margin:0 0 26px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}.card{background:#fff;border:1px solid #dfe7e1;border-radius:18px;padding:22px;box-shadow:0 8px 28px #10231c0d}
.k{color:#68776e;text-transform:uppercase;letter-spacing:.08em;font-size:12px;font-weight:800}.big{font-size:34px;font-weight:850;margin:8px 0}.pos{color:#0f766e}.neg{color:#dc2626}
.two{display:grid;grid-template-columns:1.25fr .75fr;gap:16px;margin-top:16px}@media(max-width:820px){.two{grid-template-columns:1fr}}
table{width:100%;border-collapse:collapse}th,td{text-align:left;padding:11px 8px;border-bottom:1px solid #e7ede9}th{color:#68776e;font-size:12px;text-transform:uppercase}
.bar{height:10px;background:#e8efeb;border-radius:99px;overflow:hidden}.bar i{display:block;height:100%;border-radius:99px}.row{display:flex;justify-content:space-between;gap:14px;align-items:center}
form.filters,form.entry{display:grid;gap:14px}form.filters{grid-template-columns:repeat(auto-fit,minmax(150px,1fr));align-items:end}label{font-weight:700;font-size:14px}
input,select,textarea{width:100%;margin-top:6px;padding:11px;border:1px solid #cbd8d0;border-radius:10px;font:inherit;background:#fff}.error{background:#fef2f2;border:1px solid #fecaca;color:#991b1b;padding:14px;border-radius:12px;margin-bottom:16px}
.pill{display:inline-block;padding:3px 9px;border-radius:99px;background:#ecfdf5;color:#047857;font-size:12px;font-weight:800}.pill.expense{background:#fff7ed;color:#c2410c}
footer{padding:26px 5vw;color:#68776e;border-top:1px solid #dfe7e1}.muted{color:#68776e}.danger{background:#fef2f2;color:#b91c1c;border:0;border-radius:8px;padding:7px 10px;cursor:pointer;font-weight:700}
</style></head><body><header><a class="logo" href="/">◐ Cuenta<span>Clara</span></a>
<nav><a href="/">Dashboard</a><a href="/transactions">Transactions</a><a href="/budgets">Budgets</a><a href="/export.csv">Export CSV</a></nav>
<a class="btn" href="/new" style="margin-left:auto">+ New transaction</a></header>
<main>{% block content %}{% endblock %}</main>
<footer>CuentaClara · An original project by <strong>Wilmer Prada</strong>, Python Developer in Madrid · Fictional sample data</footer></body></html>""",
"dashboard.html": """{% extends 'base.html' %}{% block content %}
<h1>Your money, made clear.</h1><p class="sub">Summary for {{ month }}, calculated server-side from SQLite.</p>
<form class="filters card" method="get" style="margin-bottom:16px"><label>Month<input type="month" name="month" value="{{ month }}"></label><button class="btn">View month</button></form>
<section class="grid">
<div class="card"><div class="k">Income</div><div class="big pos">{{ income|euros }}</div></div>
<div class="card"><div class="k">Expenses</div><div class="big neg">{{ expense|euros }}</div></div>
<div class="card"><div class="k">Balance</div><div class="big {{ 'pos' if balance>=0 else 'neg' }}">{{ balance|euros }}</div></div>
<div class="card"><div class="k">Savings rate</div><div class="big">{{ savings_rate }}%</div><span class="muted">of your income</span></div></section>
<section class="two"><div class="card"><h2>Expenses by category</h2>
{% for c in breakdown %}<div class="row"><span><i style="display:inline-block;width:11px;height:11px;border-radius:50%;background:{{c.color}}"></i> {{c.name}}</span><strong>{{c.total|euros}} · {{c.pct}}%</strong></div>
<div class="bar" style="margin:7px 0 15px"><i style="width:{{c.pct}}%;background:{{c.color}}"></i></div>{% else %}<p class="muted">No expenses this month.</p>{% endfor %}</div>
<div class="card"><h2>Budgets</h2>{% for b in budgets %}<div class="row"><span>{{b.name}}</span><strong>{{b.spent|euros}} / {{b.limit_cents|euros}}</strong></div>
<div class="bar" style="margin:7px 0 15px"><i style="width:{{[b.pct,100]|min}}%;background:{{'#dc2626' if b.pct>100 else '#0f766e'}}"></i></div>
{% if b.pct>100 %}<p class="neg">⚠ Budget exceeded by {{(b.spent-b.limit_cents)|euros}}</p>{% endif %}{% else %}<p class="muted">No budgets yet.</p>{% endfor %}
<a href="/budgets">Manage budgets →</a></div></section>
<section class="card" style="margin-top:16px"><div class="row"><h2>Recent transactions</h2><a href="/transactions?month={{month}}">View all →</a></div>
<table><tr><th>Date</th><th>Description</th><th>Category</th><th>Amount</th></tr>
{% for t in recent %}<tr><td>{{t.occurred_on}}</td><td>{{t.concept}}</td><td>{{t.category}}</td><td class="{{'pos' if t.kind=='income' else 'neg'}}"><strong>{{'+' if t.kind=='income' else '−'}}{{t.amount_cents|euros}}</strong></td></tr>{% else %}<tr><td colspan="4" class="muted">No transactions.</td></tr>{% endfor %}</table></section>{% endblock %}""",
"list.html": """{% extends 'base.html' %}{% block title %}Transactions · CuentaClara{% endblock %}{% block content %}
<h1>Transactions</h1><p class="sub">{{ items|length }} result(s) · Income {{income|euros}} · Expenses {{expense|euros}}</p>
<form class="filters card" method="get" style="margin-bottom:16px"><label>Search<input name="q" value="{{q}}" placeholder="Description…"></label>
<label>Month<input type="month" name="month" value="{{month}}"></label><label>Type<select name="type"><option value="">All</option><option value="income" {{'selected' if kind=='income'}}>Income</option><option value="expense" {{'selected' if kind=='expense'}}>Expenses</option></select></label>
<label>Category<select name="category"><option value="">All</option>{% for c in categories %}<option value="{{c.id}}" {{'selected' if category_id==c.id}}>{{c.name}}</option>{% endfor %}</select></label><button class="btn">Filter</button></form>
<section class="card"><table><tr><th>Date</th><th>Description</th><th>Category</th><th>Payment</th><th>Amount</th><th></th></tr>
{% for t in items %}<tr><td>{{t.occurred_on}}</td><td><strong>{{t.concept}}</strong>{% if t.notes %}<br><span class="muted">{{t.notes}}</span>{% endif %}</td><td><span class="pill {{t.kind}}">{{t.category}}</span></td><td>{{t.payment_method}}</td>
<td class="{{'pos' if t.kind=='income' else 'neg'}}"><strong>{{'+' if t.kind=='income' else '−'}}{{t.amount_cents|euros}}</strong></td>
<td><a href="/transaction/{{t.id}}/edit">Edit</a> <form method="post" action="/transaction/{{t.id}}/delete" style="display:inline" onsubmit="return confirm('Delete this transaction?')"><button class="danger">Delete</button></form></td></tr>
{% else %}<tr><td colspan="6" class="muted">No transactions match these filters.</td></tr>{% endfor %}</table></section>{% endblock %}""",
"form.html": """{% extends 'base.html' %}{% block title %}{{heading}} · CuentaClara{% endblock %}{% block content %}
<h1>{{heading}}</h1><p class="sub">The amount is stored in exact cents.</p>
{% if error %}<div class="error">{{error}}</div>{% endif %}
<form class="entry card" method="post" style="max-width:680px">
<label>Description<input name="concept" required maxlength="90" value="{{values.get('concept','')}}" placeholder="E.g. Groceries"></label>
<label>Type<select name="kind" id="kind"><option value="expense" {{'selected' if values.get('kind')=='expense'}}>Expense</option><option value="income" {{'selected' if values.get('kind')=='income'}}>Income</option></select></label>
<label>Category<select name="category_id" required>{% for c in categories %}<option value="{{c.id}}" data-kind="{{c.kind}}" {{'selected' if values.get('category_id')|string==c.id|string}}>{{c.name}}</option>{% endfor %}</select></label>
<label>Amount (€)<input name="amount" required inputmode="decimal" value="{{values.get('amount','')}}" placeholder="24.90"></label>
<label>Date<input type="date" name="occurred_on" required value="{{values.get('occurred_on', today)}}"></label>
<label>Payment method<select name="payment_method">{% for m in payment_methods %}<option {{'selected' if values.get('payment_method')==m}}>{{m}}</option>{% endfor %}</select></label>
<label>Notes<textarea name="notes" maxlength="240" rows="3">{{values.get('notes','')}}</textarea></label>
<div><button class="btn">Save transaction</button> <a class="btn light" href="/transactions">Cancel</a></div></form>
<script>const k=document.getElementById('kind'),c=document.querySelector('[name=category_id]');function sync(){let first=null;[...c.options].forEach(o=>{o.hidden=o.dataset.kind!==k.value;if(!o.hidden&&!first)first=o});if(c.selectedOptions[0]?.hidden&&first)c.value=first.value}k.onchange=sync;sync()</script>{% endblock %}""",
"budgets.html": """{% extends 'base.html' %}{% block title %}Budgets · CuentaClara{% endblock %}{% block content %}
<h1>Budgets</h1><p class="sub">Monthly spending limits by expense category for {{month}}.</p>
{% if error %}<div class="error">{{error}}</div>{% endif %}
<form class="filters card" method="get" style="margin-bottom:16px"><label>Month<input type="month" name="month" value="{{month}}"></label><button class="btn">View month</button></form>
<form class="filters card" method="post" style="margin-bottom:16px"><input type="hidden" name="month" value="{{month}}">
<label>Category<select name="category_id">{% for c in categories %}<option value="{{c.id}}">{{c.name}}</option>{% endfor %}</select></label>
<label>Limit (€)<input name="amount" required inputmode="decimal" placeholder="300.00"></label><button class="btn">Save budget</button></form>
<section class="card">{% for b in budgets %}<div class="row"><span><strong>{{b.name}}</strong></span><span>{{b.spent|euros}} of {{b.limit_cents|euros}} · {{b.pct}}%</span></div>
<div class="bar" style="margin:7px 0 16px"><i style="width:{{[b.pct,100]|min}}%;background:{{'#dc2626' if b.pct>100 else '#0f766e'}}"></i></div>{% else %}<p class="muted">No budgets for this month.</p>{% endfor %}</section>{% endblock %}""",
"404.html": """{% extends 'base.html' %}{% block content %}<h1>404</h1><p class="sub">This page does not exist in your accounts.</p><a class="btn" href="/">Back to the dashboard</a>{% endblock %}""",
}


def create_app(db_path=None):
    app = Flask(__name__)
    app.jinja_loader = DictLoader(TEMPLATES)
    app.jinja_env.filters["euros"] = euros
    app.config["DATABASE"] = db_path or os.environ.get(
        "CUENTACLARA_DB", os.path.join(BASE_DIR, "cuentaclara.db"))

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
            g.db.execute("PRAGMA foreign_keys=ON")
        return g.db

    @app.teardown_appcontext
    def close_db(_error):
        conn = g.pop("db", None)
        if conn:
            conn.close()

    def init_db():
        conn = db()
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS categories(
          id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL,
          kind TEXT CHECK(kind IN ('income','expense')) NOT NULL, color TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS transactions(
          id INTEGER PRIMARY KEY, concept TEXT NOT NULL,
          category_id INTEGER NOT NULL REFERENCES categories(id),
          kind TEXT CHECK(kind IN ('income','expense')) NOT NULL,
          amount_cents INTEGER CHECK(amount_cents>0) NOT NULL,
          occurred_on TEXT NOT NULL, payment_method TEXT NOT NULL, notes TEXT DEFAULT '');
        CREATE TABLE IF NOT EXISTS budgets(
          id INTEGER PRIMARY KEY, category_id INTEGER NOT NULL REFERENCES categories(id),
          month TEXT NOT NULL, limit_cents INTEGER CHECK(limit_cents>0) NOT NULL,
          UNIQUE(category_id, month));
        """)
        conn.executemany("INSERT OR IGNORE INTO categories(name,kind,color) VALUES(?,?,?)", CATEGORIES)
        if conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0] == 0:
            today = date.today()
            ids = {r["name"]: r["id"] for r in conn.execute("SELECT id,name FROM categories")}
            for concept, cat, kind, cents, day, method in SEED:
                conn.execute(
                    "INSERT INTO transactions(concept,category_id,kind,amount_cents,occurred_on,payment_method) VALUES(?,?,?,?,?,?)",
                    (concept, ids[cat], kind, cents, today.replace(day=min(day, 28)).isoformat(), method))
            month = today.strftime("%Y-%m")
            for cat, cents in SEED_BUDGETS.items():
                conn.execute("INSERT OR IGNORE INTO budgets(category_id,month,limit_cents) VALUES(?,?,?)",
                             (ids[cat], month, cents))
        conn.commit()

    with app.app_context():
        init_db()

    def categories(kind=None):
        sql = "SELECT * FROM categories" + (" WHERE kind=?" if kind else "") + " ORDER BY kind DESC,name"
        return db().execute(sql, (kind,) if kind else ()).fetchall()

    def summary(month):
        rows = db().execute(
            "SELECT kind, COALESCE(SUM(amount_cents),0) total FROM transactions WHERE substr(occurred_on,1,7)=? GROUP BY kind",
            (month,)).fetchall()
        totals = {r["kind"]: r["total"] for r in rows}
        income, expense = totals.get("income", 0), totals.get("expense", 0)
        return income, expense, income - expense

    def budget_rows(month):
        rows = db().execute("""SELECT c.name,b.limit_cents,
          COALESCE((SELECT SUM(t.amount_cents) FROM transactions t
            WHERE t.category_id=c.id AND t.kind='expense' AND substr(t.occurred_on,1,7)=b.month),0) spent
          FROM budgets b JOIN categories c ON c.id=b.category_id
          WHERE b.month=? ORDER BY c.name""", (month,)).fetchall()
        return [dict(r, pct=round(r["spent"] * 100 / r["limit_cents"])) for r in rows]

    @app.route("/")
    def dashboard():
        month = valid_month(request.args.get("month"))
        income, expense, balance = summary(month)
        rows = db().execute("""SELECT c.name,c.color,SUM(t.amount_cents) total
          FROM transactions t JOIN categories c ON c.id=t.category_id
          WHERE t.kind='expense' AND substr(t.occurred_on,1,7)=?
          GROUP BY c.id ORDER BY total DESC""", (month,)).fetchall()
        breakdown = [dict(r, pct=round(r["total"] * 100 / expense) if expense else 0) for r in rows]
        recent = db().execute("""SELECT t.*,c.name category FROM transactions t
          JOIN categories c ON c.id=t.category_id WHERE substr(t.occurred_on,1,7)=?
          ORDER BY t.occurred_on DESC,t.id DESC LIMIT 8""", (month,)).fetchall()
        rate = round(balance * 100 / income) if income else 0
        return render_template("dashboard.html", month=month, income=income, expense=expense,
                               balance=balance, savings_rate=rate, breakdown=breakdown,
                               budgets=budget_rows(month), recent=recent)

    @app.route("/transactions")
    def transactions():
        month = valid_month(request.args.get("month"))
        q = request.args.get("q", "").strip()
        kind = request.args.get("type", "")
        category_id = request.args.get("category", type=int)
        sql = """SELECT t.*,c.name category FROM transactions t
                 JOIN categories c ON c.id=t.category_id
                 WHERE substr(t.occurred_on,1,7)=?"""
        params = [month]
        if q:
            sql += " AND t.concept LIKE ?"; params.append(f"%{q}%")
        if kind in ("income", "expense"):
            sql += " AND t.kind=?"; params.append(kind)
        if category_id:
            sql += " AND t.category_id=?"; params.append(category_id)
        items = db().execute(sql + " ORDER BY t.occurred_on DESC,t.id DESC", params).fetchall()
        income = sum(t["amount_cents"] for t in items if t["kind"] == "income")
        expense = sum(t["amount_cents"] for t in items if t["kind"] == "expense")
        return render_template("list.html", items=items, month=month, q=q, kind=kind,
                               category_id=category_id, categories=categories(),
                               income=income, expense=expense)

    def read_form():
        values = {k: request.form.get(k, "").strip() for k in
                  ("concept", "kind", "category_id", "amount", "occurred_on", "payment_method", "notes")}
        if not 2 <= len(values["concept"]) <= 90:
            raise ValueError("The description must be between 2 and 90 characters.")
        if values["kind"] not in ("income", "expense"):
            raise ValueError("Select a valid type.")
        category = db().execute("SELECT * FROM categories WHERE id=?",
                                (values["category_id"],)).fetchone()
        if not category or category["kind"] != values["kind"]:
            raise ValueError("The category does not match the selected type.")
        try:
            occurred = date.fromisoformat(values["occurred_on"])
        except ValueError:
            raise ValueError("Enter a valid date.")
        if values["payment_method"] not in PAYMENT_METHODS:
            raise ValueError("Select a valid payment method.")
        return values, parse_amount(values["amount"]), occurred.isoformat()

    @app.route("/new", methods=["GET", "POST"])
    def new_transaction():
        values, error = {}, None
        if request.method == "POST":
            try:
                values, cents, occurred = read_form()
                db().execute("""INSERT INTO transactions
                  (concept,category_id,kind,amount_cents,occurred_on,payment_method,notes)
                  VALUES(?,?,?,?,?,?,?)""", (values["concept"], values["category_id"],
                  values["kind"], cents, occurred, values["payment_method"], values["notes"]))
                db().commit()
                return redirect(url_for("transactions", month=occurred[:7]))
            except ValueError as exc:
                values = dict(request.form); error = str(exc)
        return render_template("form.html", heading="New transaction", values=values,
                               categories=categories(), error=error,
                               payment_methods=PAYMENT_METHODS, today=date.today().isoformat())

    @app.route("/transaction/<int:item_id>/edit", methods=["GET", "POST"])
    def edit_transaction(item_id):
        item = db().execute("SELECT * FROM transactions WHERE id=?", (item_id,)).fetchone()
        if not item:
            abort(404)
        values = dict(item)
        values["amount"] = f"{item['amount_cents'] / 100:.2f}"
        error = None
        if request.method == "POST":
            try:
                values, cents, occurred = read_form()
                db().execute("""UPDATE transactions SET concept=?,category_id=?,kind=?,
                  amount_cents=?,occurred_on=?,payment_method=?,notes=? WHERE id=?""",
                  (values["concept"], values["category_id"], values["kind"], cents,
                   occurred, values["payment_method"], values["notes"], item_id))
                db().commit()
                return redirect(url_for("transactions", month=occurred[:7]))
            except ValueError as exc:
                values = dict(request.form); error = str(exc)
        return render_template("form.html", heading="Edit transaction", values=values,
                               categories=categories(), error=error,
                               payment_methods=PAYMENT_METHODS, today=date.today().isoformat())

    @app.route("/transaction/<int:item_id>/delete", methods=["POST"])
    def delete_transaction(item_id):
        item = db().execute("SELECT occurred_on FROM transactions WHERE id=?", (item_id,)).fetchone()
        if not item:
            abort(404)
        db().execute("DELETE FROM transactions WHERE id=?", (item_id,))
        db().commit()
        return redirect(url_for("transactions", month=item["occurred_on"][:7]))

    @app.route("/budgets", methods=["GET", "POST"])
    def budgets():
        month = valid_month(request.values.get("month"))
        error = None
        if request.method == "POST":
            try:
                category = db().execute("SELECT * FROM categories WHERE id=? AND kind='expense'",
                                        (request.form.get("category_id"),)).fetchone()
                if not category:
                    raise ValueError("Select a valid expense category.")
                cents = parse_amount(request.form.get("amount"))
                db().execute("""INSERT INTO budgets(category_id,month,limit_cents) VALUES(?,?,?)
                  ON CONFLICT(category_id,month) DO UPDATE SET limit_cents=excluded.limit_cents""",
                  (category["id"], month, cents))
                db().commit()
                return redirect(url_for("budgets", month=month))
            except ValueError as exc:
                error = str(exc)
        return render_template("budgets.html", month=month, budgets=budget_rows(month),
                               categories=categories("expense"), error=error)

    @app.route("/export.csv")
    def export_csv():
        month = valid_month(request.args.get("month"))
        rows = db().execute("""SELECT t.occurred_on,t.concept,c.name,t.kind,
          t.amount_cents,t.payment_method,t.notes FROM transactions t
          JOIN categories c ON c.id=t.category_id WHERE substr(t.occurred_on,1,7)=?
          ORDER BY t.occurred_on,t.id""", (month,)).fetchall()
        output = io.StringIO(); writer = csv.writer(output)
        writer.writerow(["date", "description", "category", "type", "amount_eur", "payment_method", "notes"])
        for r in rows:
            writer.writerow([r[0], r[1], r[2], r[3], f"{r[4] / 100:.2f}", r[5], r[6]])
        return Response(output.getvalue(), mimetype="text/csv",
                        headers={"Content-Disposition": f"attachment; filename=cuentaclara-{month}.csv"})

    @app.route("/api/summary")
    def api_summary():
        month = valid_month(request.args.get("month"))
        income, expense, balance = summary(month)
        return jsonify(month=month, income_cents=income, expense_cents=expense,
                       balance_cents=balance, currency="EUR",
                       budgets=[dict(b) for b in budget_rows(month)])

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("404.html"), 404

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
