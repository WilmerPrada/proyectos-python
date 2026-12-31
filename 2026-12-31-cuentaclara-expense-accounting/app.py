"""CuentaClara — contabilidad de gastos con Flask y SQLite.

Autor: Wilmer Prada, Python Developer, Madrid.
Los importes se guardan como céntimos enteros para evitar errores de
coma flotante. Todos los datos de ejemplo son ficticios.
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
    ("Nómina", "income", "#0f766e"), ("Freelance", "income", "#15803d"),
    ("Otros ingresos", "income", "#65a30d"), ("Vivienda", "expense", "#7c3aed"),
    ("Alimentación", "expense", "#ea580c"), ("Transporte", "expense", "#0284c7"),
    ("Salud", "expense", "#db2777"), ("Ocio", "expense", "#d97706"),
    ("Servicios", "expense", "#475569"), ("Educación", "expense", "#4f46e5"),
]
SEED = [
    ("Nómina diciembre", "Nómina", "income", 245000, 1, "Transferencia"),
    ("Proyecto freelance", "Freelance", "income", 42000, 12, "Transferencia"),
    ("Alquiler", "Vivienda", "expense", 95000, 2, "Domiciliación"),
    ("Supermercado semanal", "Alimentación", "expense", 8640, 5, "Tarjeta"),
    ("Abono transporte", "Transporte", "expense", 5500, 3, "Tarjeta"),
    ("Fibra y móvil", "Servicios", "expense", 4990, 8, "Domiciliación"),
    ("Cena con amigos", "Ocio", "expense", 3850, 14, "Tarjeta"),
    ("Curso de Python", "Educación", "expense", 7900, 18, "Tarjeta"),
    ("Farmacia", "Salud", "expense", 2345, 20, "Tarjeta"),
]
SEED_BUDGETS = {"Vivienda": 100000, "Alimentación": 40000, "Transporte": 8000,
                "Ocio": 15000, "Servicios": 12000, "Educación": 10000}


def euros(cents):
    sign = "-" if cents < 0 else ""
    cents = abs(int(cents))
    return f"{sign}{cents // 100:,}".replace(",", ".") + f",{cents % 100:02d} €"


def parse_amount(raw):
    """Convierte '12,50' o '12.50' a céntimos enteros positivos."""
    text = (raw or "").strip().replace("€", "").replace(" ", "")
    if not re.fullmatch(r"\d+([.,]\d{1,2})?", text):
        raise ValueError("Introduce un importe válido, por ejemplo 24,90.")
    try:
        cents = int((Decimal(text.replace(",", ".")) * 100).to_integral_value())
    except InvalidOperation:
        raise ValueError("Introduce un importe válido, por ejemplo 24,90.")
    if cents <= 0 or cents > 100_000_000:
        raise ValueError("El importe debe estar entre 0,01 € y 1.000.000 €.")
    return cents


def valid_month(raw):
    if raw and re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", raw):
        return raw
    return date.today().strftime("%Y-%m")


TEMPLATES = {
"base.html": """<!doctype html><html lang="es"><head><meta charset="utf-8">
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
<nav><a href="/">Panel</a><a href="/movimientos">Movimientos</a><a href="/presupuestos">Presupuestos</a><a href="/exportar.csv">Exportar CSV</a></nav>
<a class="btn" href="/nuevo" style="margin-left:auto">+ Nuevo movimiento</a></header>
<main>{% block content %}{% endblock %}</main>
<footer>CuentaClara · Proyecto original de <strong>Wilmer Prada</strong>, Python Developer en Madrid · Datos de ejemplo ficticios</footer></body></html>""",
"dashboard.html": """{% extends 'base.html' %}{% block content %}
<h1>Tu dinero, claro.</h1><p class="sub">Resumen de {{ month }} calculado en el servidor desde SQLite.</p>
<form class="filters card" method="get" style="margin-bottom:16px"><label>Mes<input type="month" name="mes" value="{{ month }}"></label><button class="btn">Ver mes</button></form>
<section class="grid">
<div class="card"><div class="k">Ingresos</div><div class="big pos">{{ income|euros }}</div></div>
<div class="card"><div class="k">Gastos</div><div class="big neg">{{ expense|euros }}</div></div>
<div class="card"><div class="k">Balance</div><div class="big {{ 'pos' if balance>=0 else 'neg' }}">{{ balance|euros }}</div></div>
<div class="card"><div class="k">Tasa de ahorro</div><div class="big">{{ savings_rate }}%</div><span class="muted">de tus ingresos</span></div></section>
<section class="two"><div class="card"><h2>Gastos por categoría</h2>
{% for c in breakdown %}<div class="row"><span><i style="display:inline-block;width:11px;height:11px;border-radius:50%;background:{{c.color}}"></i> {{c.name}}</span><strong>{{c.total|euros}} · {{c.pct}}%</strong></div>
<div class="bar" style="margin:7px 0 15px"><i style="width:{{c.pct}}%;background:{{c.color}}"></i></div>{% else %}<p class="muted">Sin gastos este mes.</p>{% endfor %}</div>
<div class="card"><h2>Presupuestos</h2>{% for b in budgets %}<div class="row"><span>{{b.name}}</span><strong>{{b.spent|euros}} / {{b.limit_cents|euros}}</strong></div>
<div class="bar" style="margin:7px 0 15px"><i style="width:{{[b.pct,100]|min}}%;background:{{'#dc2626' if b.pct>100 else '#0f766e'}}"></i></div>
{% if b.pct>100 %}<p class="neg">⚠ Presupuesto superado en {{(b.spent-b.limit_cents)|euros}}</p>{% endif %}{% else %}<p class="muted">Aún no hay presupuestos.</p>{% endfor %}
<a href="/presupuestos">Gestionar presupuestos →</a></div></section>
<section class="card" style="margin-top:16px"><div class="row"><h2>Movimientos recientes</h2><a href="/movimientos?mes={{month}}">Ver todos →</a></div>
<table><tr><th>Fecha</th><th>Concepto</th><th>Categoría</th><th>Importe</th></tr>
{% for t in recent %}<tr><td>{{t.occurred_on}}</td><td>{{t.concept}}</td><td>{{t.category}}</td><td class="{{'pos' if t.kind=='income' else 'neg'}}"><strong>{{'+' if t.kind=='income' else '−'}}{{t.amount_cents|euros}}</strong></td></tr>{% else %}<tr><td colspan="4" class="muted">Sin movimientos.</td></tr>{% endfor %}</table></section>{% endblock %}""",
"list.html": """{% extends 'base.html' %}{% block title %}Movimientos · CuentaClara{% endblock %}{% block content %}
<h1>Movimientos</h1><p class="sub">{{ items|length }} resultado(s) · Ingresos {{income|euros}} · Gastos {{expense|euros}}</p>
<form class="filters card" method="get" style="margin-bottom:16px"><label>Buscar<input name="q" value="{{q}}" placeholder="Concepto…"></label>
<label>Mes<input type="month" name="mes" value="{{month}}"></label><label>Tipo<select name="tipo"><option value="">Todos</option><option value="income" {{'selected' if kind=='income'}}>Ingresos</option><option value="expense" {{'selected' if kind=='expense'}}>Gastos</option></select></label>
<label>Categoría<select name="categoria"><option value="">Todas</option>{% for c in categories %}<option value="{{c.id}}" {{'selected' if category_id==c.id}}>{{c.name}}</option>{% endfor %}</select></label><button class="btn">Filtrar</button></form>
<section class="card"><table><tr><th>Fecha</th><th>Concepto</th><th>Categoría</th><th>Pago</th><th>Importe</th><th></th></tr>
{% for t in items %}<tr><td>{{t.occurred_on}}</td><td><strong>{{t.concept}}</strong>{% if t.notes %}<br><span class="muted">{{t.notes}}</span>{% endif %}</td><td><span class="pill {{t.kind}}">{{t.category}}</span></td><td>{{t.payment_method}}</td>
<td class="{{'pos' if t.kind=='income' else 'neg'}}"><strong>{{'+' if t.kind=='income' else '−'}}{{t.amount_cents|euros}}</strong></td>
<td><a href="/movimiento/{{t.id}}/editar">Editar</a> <form method="post" action="/movimiento/{{t.id}}/eliminar" style="display:inline" onsubmit="return confirm('¿Eliminar este movimiento?')"><button class="danger">Eliminar</button></form></td></tr>
{% else %}<tr><td colspan="6" class="muted">Ningún movimiento coincide con los filtros.</td></tr>{% endfor %}</table></section>{% endblock %}""",
"form.html": """{% extends 'base.html' %}{% block title %}{{heading}} · CuentaClara{% endblock %}{% block content %}
<h1>{{heading}}</h1><p class="sub">El importe se guarda en céntimos exactos.</p>
{% if error %}<div class="error">{{error}}</div>{% endif %}
<form class="entry card" method="post" style="max-width:680px">
<label>Concepto<input name="concept" required maxlength="90" value="{{values.get('concept','')}}" placeholder="Ej.: Supermercado"></label>
<label>Tipo<select name="kind" id="kind"><option value="expense" {{'selected' if values.get('kind')=='expense'}}>Gasto</option><option value="income" {{'selected' if values.get('kind')=='income'}}>Ingreso</option></select></label>
<label>Categoría<select name="category_id" required>{% for c in categories %}<option value="{{c.id}}" data-kind="{{c.kind}}" {{'selected' if values.get('category_id')|string==c.id|string}}>{{c.name}}</option>{% endfor %}</select></label>
<label>Importe (€)<input name="amount" required inputmode="decimal" value="{{values.get('amount','')}}" placeholder="24,90"></label>
<label>Fecha<input type="date" name="occurred_on" required value="{{values.get('occurred_on', today)}}"></label>
<label>Método de pago<select name="payment_method">{% for m in ['Tarjeta','Transferencia','Domiciliación','Efectivo'] %}<option {{'selected' if values.get('payment_method')==m}}>{{m}}</option>{% endfor %}</select></label>
<label>Notas<textarea name="notes" maxlength="240" rows="3">{{values.get('notes','')}}</textarea></label>
<div><button class="btn">Guardar movimiento</button> <a class="btn light" href="/movimientos">Cancelar</a></div></form>
<script>const k=document.getElementById('kind'),c=document.querySelector('[name=category_id]');function sync(){let first=null;[...c.options].forEach(o=>{o.hidden=o.dataset.kind!==k.value;if(!o.hidden&&!first)first=o});if(c.selectedOptions[0]?.hidden&&first)c.value=first.value}k.onchange=sync;sync()</script>{% endblock %}""",
"budgets.html": """{% extends 'base.html' %}{% block title %}Presupuestos · CuentaClara{% endblock %}{% block content %}
<h1>Presupuestos</h1><p class="sub">Límites mensuales por categoría de gasto para {{month}}.</p>
{% if error %}<div class="error">{{error}}</div>{% endif %}
<form class="filters card" method="get" style="margin-bottom:16px"><label>Mes<input type="month" name="mes" value="{{month}}"></label><button class="btn">Ver mes</button></form>
<form class="filters card" method="post" style="margin-bottom:16px"><input type="hidden" name="month" value="{{month}}">
<label>Categoría<select name="category_id">{% for c in categories %}<option value="{{c.id}}">{{c.name}}</option>{% endfor %}</select></label>
<label>Límite (€)<input name="amount" required inputmode="decimal" placeholder="300,00"></label><button class="btn">Guardar presupuesto</button></form>
<section class="card">{% for b in budgets %}<div class="row"><span><strong>{{b.name}}</strong></span><span>{{b.spent|euros}} de {{b.limit_cents|euros}} · {{b.pct}}%</span></div>
<div class="bar" style="margin:7px 0 16px"><i style="width:{{[b.pct,100]|min}}%;background:{{'#dc2626' if b.pct>100 else '#0f766e'}}"></i></div>{% else %}<p class="muted">Sin presupuestos para este mes.</p>{% endfor %}</section>{% endblock %}""",
"404.html": """{% extends 'base.html' %}{% block content %}<h1>404</h1><p class="sub">Esta página no existe en tu contabilidad.</p><a class="btn" href="/">Volver al panel</a>{% endblock %}""",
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
        month = valid_month(request.args.get("mes"))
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

    @app.route("/movimientos")
    def transactions():
        month = valid_month(request.args.get("mes"))
        q = request.args.get("q", "").strip()
        kind = request.args.get("tipo", "")
        category_id = request.args.get("categoria", type=int)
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
            raise ValueError("El concepto debe tener entre 2 y 90 caracteres.")
        if values["kind"] not in ("income", "expense"):
            raise ValueError("Selecciona un tipo válido.")
        category = db().execute("SELECT * FROM categories WHERE id=?",
                                (values["category_id"],)).fetchone()
        if not category or category["kind"] != values["kind"]:
            raise ValueError("La categoría no corresponde al tipo seleccionado.")
        try:
            occurred = date.fromisoformat(values["occurred_on"])
        except ValueError:
            raise ValueError("Introduce una fecha válida.")
        if values["payment_method"] not in ("Tarjeta", "Transferencia", "Domiciliación", "Efectivo"):
            raise ValueError("Selecciona un método de pago válido.")
        return values, parse_amount(values["amount"]), occurred.isoformat()

    @app.route("/nuevo", methods=["GET", "POST"])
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
                return redirect(url_for("transactions", mes=occurred[:7]))
            except ValueError as exc:
                values = dict(request.form); error = str(exc)
        return render_template("form.html", heading="Nuevo movimiento", values=values,
                               categories=categories(), error=error, today=date.today().isoformat())

    @app.route("/movimiento/<int:item_id>/editar", methods=["GET", "POST"])
    def edit_transaction(item_id):
        item = db().execute("SELECT * FROM transactions WHERE id=?", (item_id,)).fetchone()
        if not item:
            abort(404)
        values = dict(item)
        values["amount"] = f"{item['amount_cents'] / 100:.2f}".replace(".", ",")
        error = None
        if request.method == "POST":
            try:
                values, cents, occurred = read_form()
                db().execute("""UPDATE transactions SET concept=?,category_id=?,kind=?,
                  amount_cents=?,occurred_on=?,payment_method=?,notes=? WHERE id=?""",
                  (values["concept"], values["category_id"], values["kind"], cents,
                   occurred, values["payment_method"], values["notes"], item_id))
                db().commit()
                return redirect(url_for("transactions", mes=occurred[:7]))
            except ValueError as exc:
                values = dict(request.form); error = str(exc)
        return render_template("form.html", heading="Editar movimiento", values=values,
                               categories=categories(), error=error, today=date.today().isoformat())

    @app.route("/movimiento/<int:item_id>/eliminar", methods=["POST"])
    def delete_transaction(item_id):
        item = db().execute("SELECT occurred_on FROM transactions WHERE id=?", (item_id,)).fetchone()
        if not item:
            abort(404)
        db().execute("DELETE FROM transactions WHERE id=?", (item_id,))
        db().commit()
        return redirect(url_for("transactions", mes=item["occurred_on"][:7]))

    @app.route("/presupuestos", methods=["GET", "POST"])
    def budgets():
        month = valid_month(request.values.get("mes") or request.values.get("month"))
        error = None
        if request.method == "POST":
            try:
                category = db().execute("SELECT * FROM categories WHERE id=? AND kind='expense'",
                                        (request.form.get("category_id"),)).fetchone()
                if not category:
                    raise ValueError("Selecciona una categoría de gasto válida.")
                cents = parse_amount(request.form.get("amount"))
                db().execute("""INSERT INTO budgets(category_id,month,limit_cents) VALUES(?,?,?)
                  ON CONFLICT(category_id,month) DO UPDATE SET limit_cents=excluded.limit_cents""",
                  (category["id"], month, cents))
                db().commit()
                return redirect(url_for("budgets", mes=month))
            except ValueError as exc:
                error = str(exc)
        return render_template("budgets.html", month=month, budgets=budget_rows(month),
                               categories=categories("expense"), error=error)

    @app.route("/exportar.csv")
    def export_csv():
        month = valid_month(request.args.get("mes"))
        rows = db().execute("""SELECT t.occurred_on,t.concept,c.name,t.kind,
          t.amount_cents,t.payment_method,t.notes FROM transactions t
          JOIN categories c ON c.id=t.category_id WHERE substr(t.occurred_on,1,7)=?
          ORDER BY t.occurred_on,t.id""", (month,)).fetchall()
        output = io.StringIO(); writer = csv.writer(output, delimiter=";")
        writer.writerow(["fecha", "concepto", "categoria", "tipo", "importe_eur", "pago", "notas"])
        for r in rows:
            writer.writerow([r[0], r[1], r[2], r[3], f"{r[4] / 100:.2f}", r[5], r[6]])
        return Response("\ufeff" + output.getvalue(), mimetype="text/csv",
                        headers={"Content-Disposition": f"attachment; filename=cuentaclara-{month}.csv"})

    @app.route("/api/resumen")
    def api_summary():
        month = valid_month(request.args.get("mes"))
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
