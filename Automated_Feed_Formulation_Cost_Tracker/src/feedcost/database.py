import sqlite3
from pathlib import Path
from datetime import date, datetime, timezone

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS ingredient_prices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    price_date TEXT NOT NULL,
    ingredient TEXT NOT NULL,
    price_per_kg_usd REAL NOT NULL CHECK(price_per_kg_usd > 0),
    source TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE(price_date, ingredient, source)
);
CREATE TABLE IF NOT EXISTS formulations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    formulation_date TEXT NOT NULL,
    ration_name TEXT NOT NULL,
    batch_kg REAL NOT NULL,
    total_cost_usd REAL NOT NULL,
    cost_per_kg_usd REAL NOT NULL,
    status TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS formulation_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    formulation_id INTEGER NOT NULL REFERENCES formulations(id) ON DELETE CASCADE,
    ingredient TEXT NOT NULL,
    inclusion_kg REAL NOT NULL,
    inclusion_pct REAL NOT NULL,
    price_per_kg_usd REAL NOT NULL,
    line_cost_usd REAL NOT NULL
);
"""

def connect(db_path):
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    return conn

def record_prices(conn, ingredients, price_date=None, source="local_csv"):
    day = price_date or date.today().isoformat()
    now = datetime.now(timezone.utc).isoformat()
    with conn:
        for item in ingredients:
            conn.execute("""
                INSERT INTO ingredient_prices(price_date, ingredient, price_per_kg_usd, source, created_at)
                VALUES(?,?,?,?,?)
                ON CONFLICT(price_date, ingredient, source)
                DO UPDATE SET price_per_kg_usd=excluded.price_per_kg_usd,
                              created_at=excluded.created_at
            """, (day, item.name, item.price_per_kg_usd, source, now))

def save_formulation(conn, ration_name, batch_kg, result):
    now = datetime.now(timezone.utc).isoformat()
    with conn:
        cur = conn.execute("""
            INSERT INTO formulations(created_at, formulation_date, ration_name, batch_kg,
                total_cost_usd, cost_per_kg_usd, status)
            VALUES(?,?,?,?,?,?,?)
        """, (now, now[:10], ration_name, batch_kg, result["total_cost_usd"],
              result["cost_per_kg_usd"], "optimal"))
        formulation_id = cur.lastrowid
        for row in result["ingredients"]:
            conn.execute("""
                INSERT INTO formulation_items(formulation_id, ingredient, inclusion_kg,
                    inclusion_pct, price_per_kg_usd, line_cost_usd)
                VALUES(?,?,?,?,?,?)
            """, (formulation_id, row["ingredient"], row["kg"], row["inclusion_pct"],
                  row["price_per_kg_usd"], row["line_cost_usd"]))
    return formulation_id

def history(conn, limit=30):
    return conn.execute("""
        SELECT formulation_date, ration_name, batch_kg, total_cost_usd, cost_per_kg_usd
        FROM formulations ORDER BY id DESC LIMIT ?
    """, (limit,)).fetchall()
