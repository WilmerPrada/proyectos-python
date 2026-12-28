"""StockPilot — a short, professional inventory platform.

Flask + SQLite (sqlite3). Products belong to a category and a supplier;
every stock change is recorded as a movement.
"""
import sqlite3

from flask import Flask, abort, flash, redirect, render_template, request, url_for

from db import get_db, init_db

app = Flask(__name__)
app.secret_key = "stockpilot-demo-only-change-me"
init_db()

PRODUCT_SELECT = """
SELECT p.*, c.name AS category_name, s.name AS supplier_name
FROM products p
JOIN categories c ON c.id = p.category_id
JOIN suppliers s ON s.id = p.supplier_id
"""


@app.route("/")
def dashboard():
    conn = get_db()
    stats = {
        "products": conn.execute("SELECT COUNT(*) FROM products").fetchone()[0],
        "units": conn.execute("SELECT COALESCE(SUM(stock),0) FROM products").fetchone()[0],
        "value": conn.execute(
            "SELECT COALESCE(SUM(stock*price),0) FROM products").fetchone()[0],
        "low": conn.execute(
            "SELECT COUNT(*) FROM products WHERE stock <= reorder_level").fetchone()[0],
        "suppliers": conn.execute("SELECT COUNT(*) FROM suppliers").fetchone()[0],
        "movements": conn.execute("SELECT COUNT(*) FROM stock_movements").fetchone()[0],
    }
    low_stock = conn.execute(
        PRODUCT_SELECT + "WHERE p.stock <= p.reorder_level ORDER BY p.stock ASC LIMIT 6"
    ).fetchall()
    recent = conn.execute(
        "SELECT m.*, p.name AS product_name, p.sku FROM stock_movements m "
        "JOIN products p ON p.id=m.product_id ORDER BY m.id DESC LIMIT 6").fetchall()
    conn.close()
    return render_template("dashboard.html", stats=stats, low_stock=low_stock, recent=recent)


@app.route("/products")
def products():
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "")
    status = request.args.get("status", "")
    sql, params = PRODUCT_SELECT + "WHERE 1=1 ", []
    if q:
        sql += "AND (p.name LIKE ? OR p.sku LIKE ? OR p.location LIKE ?) "
        params += [f"%{q}%"] * 3
    if category.isdigit():
        sql += "AND p.category_id = ? "
        params.append(int(category))
    if status == "low":
        sql += "AND p.stock <= p.reorder_level "
    elif status == "ok":
        sql += "AND p.stock > p.reorder_level "
    sql += "ORDER BY p.name"
    conn = get_db()
    rows = conn.execute(sql, params).fetchall()
    categories = conn.execute("SELECT * FROM categories ORDER BY name").fetchall()
    conn.close()
    return render_template("products.html", products=rows, categories=categories,
                           q=q, category=category, status=status)


def _form_options(conn):
    return (conn.execute("SELECT * FROM categories ORDER BY name").fetchall(),
            conn.execute("SELECT * FROM suppliers ORDER BY name").fetchall())


def _validate(form):
    errors = []
    name, sku = form.get("name", "").strip(), form.get("sku", "").strip().upper()
    if len(name) < 3:
        errors.append("Name must have at least 3 characters.")
    if len(sku) < 3:
        errors.append("SKU must have at least 3 characters.")
    try:
        price = float(form.get("price", ""))
        stock = int(form.get("stock", ""))
        reorder = int(form.get("reorder_level", ""))
        if price < 0 or stock < 0 or reorder < 0:
            errors.append("Price, stock and reorder level cannot be negative.")
    except ValueError:
        price = stock = reorder = 0
        errors.append("Price, stock and reorder level must be numbers.")
    if not form.get("category_id", "").isdigit() or not form.get("supplier_id", "").isdigit():
        errors.append("Choose a category and a supplier.")
    data = dict(name=name, sku=sku, price=price, stock=stock, reorder_level=reorder,
                category_id=form.get("category_id"), supplier_id=form.get("supplier_id"),
                location=form.get("location", "").strip())
    return data, errors


@app.route("/products/new", methods=["GET", "POST"])
def product_new():
    conn = get_db()
    categories, suppliers = _form_options(conn)
    if request.method == "POST":
        data, errors = _validate(request.form)
        if not errors:
            try:
                cur = conn.execute(
                    "INSERT INTO products(sku,name,category_id,supplier_id,price,stock,"
                    "reorder_level,location) VALUES (:sku,:name,:category_id,:supplier_id,"
                    ":price,:stock,:reorder_level,:location)", data)
                conn.execute(
                    "INSERT INTO stock_movements(product_id,kind,quantity,note) "
                    "VALUES (?,?,?,?)", (cur.lastrowid, "in", data["stock"], "Product created"))
                conn.commit()
                flash(f"Product {data['sku']} created.", "success")
                conn.close()
                return redirect(url_for("product_detail", product_id=cur.lastrowid))
            except sqlite3.IntegrityError:
                errors.append("That SKU already exists.")
        for e in errors:
            flash(e, "danger")
        conn.close()
        return render_template("product_form.html", product=data, categories=categories,
                               suppliers=suppliers, mode="new")
    conn.close()
    return render_template("product_form.html", product={}, categories=categories,
                           suppliers=suppliers, mode="new")


@app.route("/products/<int:product_id>")
def product_detail(product_id):
    conn = get_db()
    product = conn.execute(PRODUCT_SELECT + "WHERE p.id=?", (product_id,)).fetchone()
    if product is None:
        conn.close()
        abort(404)
    movements = conn.execute(
        "SELECT * FROM stock_movements WHERE product_id=? ORDER BY id DESC LIMIT 12",
        (product_id,)).fetchall()
    conn.close()
    return render_template("product_detail.html", product=product, movements=movements)


@app.route("/products/<int:product_id>/edit", methods=["GET", "POST"])
def product_edit(product_id):
    conn = get_db()
    product = conn.execute("SELECT * FROM products WHERE id=?", (product_id,)).fetchone()
    if product is None:
        conn.close()
        abort(404)
    categories, suppliers = _form_options(conn)
    if request.method == "POST":
        data, errors = _validate(request.form)
        if not errors:
            try:
                conn.execute(
                    "UPDATE products SET sku=:sku,name=:name,category_id=:category_id,"
                    "supplier_id=:supplier_id,price=:price,stock=:stock,"
                    "reorder_level=:reorder_level,location=:location WHERE id=:id",
                    {**data, "id": product_id})
                conn.commit()
                flash("Product updated.", "success")
                conn.close()
                return redirect(url_for("product_detail", product_id=product_id))
            except sqlite3.IntegrityError:
                errors.append("That SKU already exists.")
        for e in errors:
            flash(e, "danger")
        conn.close()
        return render_template("product_form.html", product={**data, "id": product_id},
                               categories=categories, suppliers=suppliers, mode="edit")
    conn.close()
    return render_template("product_form.html", product=product, categories=categories,
                           suppliers=suppliers, mode="edit")


@app.route("/products/<int:product_id>/delete", methods=["POST"])
def product_delete(product_id):
    conn = get_db()
    conn.execute("DELETE FROM products WHERE id=?", (product_id,))
    conn.commit()
    conn.close()
    flash("Product deleted.", "success")
    return redirect(url_for("products"))


@app.route("/products/<int:product_id>/move", methods=["POST"])
def product_move(product_id):
    kind = request.form.get("kind", "")
    note = request.form.get("note", "").strip()[:120]
    try:
        qty = int(request.form.get("quantity", ""))
    except ValueError:
        qty = 0
    if kind not in ("in", "out") or qty <= 0:
        flash("Enter a movement type and a positive quantity.", "danger")
        return redirect(url_for("product_detail", product_id=product_id))
    delta = qty if kind == "in" else -qty
    conn = get_db()
    row = conn.execute("SELECT stock FROM products WHERE id=?", (product_id,)).fetchone()
    if row is None:
        conn.close()
        abort(404)
    if row["stock"] + delta < 0:
        conn.close()
        flash("Not enough stock for that movement.", "danger")
        return redirect(url_for("product_detail", product_id=product_id))
    conn.execute("UPDATE products SET stock = stock + ? WHERE id=?", (delta, product_id))
    conn.execute("INSERT INTO stock_movements(product_id,kind,quantity,note) VALUES (?,?,?,?)",
                 (product_id, kind, delta, note or ("Stock in" if kind == "in" else "Stock out")))
    conn.commit()
    conn.close()
    flash("Stock movement recorded.", "success")
    return redirect(url_for("product_detail", product_id=product_id))


@app.route("/suppliers", methods=["GET", "POST"])
def suppliers():
    conn = get_db()
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        contact = request.form.get("contact", "").strip()
        try:
            lead = int(request.form.get("lead_days", "3"))
        except ValueError:
            lead = -1
        if len(name) < 3 or lead < 0:
            flash("Supplier needs a name and a valid lead time.", "danger")
        else:
            try:
                conn.execute("INSERT INTO suppliers(name,contact,lead_days) VALUES (?,?,?)",
                             (name, contact, lead))
                conn.commit()
                flash("Supplier added.", "success")
            except sqlite3.IntegrityError:
                flash("That supplier already exists.", "danger")
    rows = conn.execute(
        "SELECT s.*, COUNT(p.id) AS product_count FROM suppliers s "
        "LEFT JOIN products p ON p.supplier_id=s.id GROUP BY s.id ORDER BY s.name").fetchall()
    conn.close()
    return render_template("suppliers.html", suppliers=rows)


@app.route("/movements")
def movements():
    conn = get_db()
    rows = conn.execute(
        "SELECT m.*, p.name AS product_name, p.sku FROM stock_movements m "
        "JOIN products p ON p.id=m.product_id ORDER BY m.id DESC LIMIT 100").fetchall()
    conn.close()
    return render_template("movements.html", movements=rows)


@app.route("/help")
def help_page():
    return render_template("help.html")


@app.errorhandler(404)
def not_found(_error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
