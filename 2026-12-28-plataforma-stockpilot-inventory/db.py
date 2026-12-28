"""SQLite layer for StockPilot (standard library sqlite3)."""
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("STOCKPILOT_DB", os.path.join(BASE_DIR, "stockpilot.db"))


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


SCHEMA = """
CREATE TABLE IF NOT EXISTS suppliers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    contact TEXT NOT NULL DEFAULT '',
    lead_days INTEGER NOT NULL DEFAULT 3 CHECK (lead_days >= 0)
);
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    description TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sku TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    category_id INTEGER NOT NULL REFERENCES categories(id),
    supplier_id INTEGER NOT NULL REFERENCES suppliers(id),
    price REAL NOT NULL CHECK (price >= 0),
    stock INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
    reorder_level INTEGER NOT NULL DEFAULT 5 CHECK (reorder_level >= 0),
    location TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS stock_movements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    kind TEXT NOT NULL CHECK (kind IN ('in','out','adjustment')),
    quantity INTEGER NOT NULL,
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""

SUPPLIERS = [
    ("Northwind Supplies", "orders@example.com", 4),
    ("Alpine Office Co.", "sales@example.com", 6),
    ("Bluepeak Logistics", "hello@example.com", 3),
]
CATEGORIES = [
    ("Office", "Everyday office essentials"),
    ("Hardware", "Tools, cables and devices"),
    ("Packaging", "Boxes, labels and protection"),
    ("Cleaning", "Care and cleaning supplies"),
]
PRODUCTS = [
    ("SP-1001", "A4 Recycled Notebook", 1, 1, 4.90, 128, 30, "Aisle A · Shelf 2"),
    ("SP-1002", "Gel Pen Pack (12)", 1, 1, 7.50, 18, 25, "Aisle A · Shelf 3"),
    ("SP-2001", "USB-C Cable 1.5 m", 2, 3, 9.99, 64, 20, "Aisle B · Shelf 1"),
    ("SP-2002", "Wireless Mouse", 2, 3, 19.90, 9, 15, "Aisle B · Shelf 2"),
    ("SP-3001", "Shipping Box Medium", 3, 2, 1.80, 340, 80, "Aisle C · Floor"),
    ("SP-3002", "Fragile Labels (roll)", 3, 2, 5.20, 42, 20, "Aisle C · Shelf 1"),
    ("SP-4001", "Microfibre Cloths (10)", 4, 1, 6.40, 7, 20, "Aisle D · Shelf 1"),
    ("SP-4002", "Desk Cleaner 500 ml", 4, 1, 8.10, 55, 15, "Aisle D · Shelf 2"),
]


def init_db():
    conn = get_db()
    try:
        conn.executescript(SCHEMA)
        if conn.execute("SELECT COUNT(*) FROM suppliers").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO suppliers(name, contact, lead_days) VALUES (?,?,?)", SUPPLIERS)
            conn.executemany(
                "INSERT INTO categories(name, description) VALUES (?,?)", CATEGORIES)
            conn.executemany(
                "INSERT INTO products(sku,name,category_id,supplier_id,price,stock,"
                "reorder_level,location) VALUES (?,?,?,?,?,?,?,?)", PRODUCTS)
            conn.executemany(
                "INSERT INTO stock_movements(product_id,kind,quantity,note) VALUES (?,?,?,?)",
                [(1, "in", 150, "Opening stock"), (2, "out", -12, "Office restock"),
                 (4, "out", -6, "Team laptops"), (5, "in", 200, "Supplier delivery")])
        conn.commit()
    finally:
        conn.close()
