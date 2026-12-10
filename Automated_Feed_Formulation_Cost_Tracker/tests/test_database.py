from pathlib import Path
from feedcost.data import load_ingredients
from feedcost.database import connect, record_prices, save_formulation, history
from feedcost.optimizer import formulate_least_cost
from feedcost.data import load_specifications

ROOT = Path(__file__).resolve().parents[1]

def test_price_upsert_and_history_persistence(tmp_path):
    db = tmp_path / "test.db"
    ingredients = load_ingredients(ROOT / "data/ingredients.csv")
    conn = connect(db)
    try:
        record_prices(conn, ingredients, price_date="2026-01-01")
        record_prices(conn, ingredients, price_date="2026-01-01")
        count = conn.execute("SELECT COUNT(*) FROM ingredient_prices").fetchone()[0]
        assert count == len(ingredients)
        specs = load_specifications(ROOT / "data/specifications.json")
        result = formulate_least_cost(ingredients, specs["broiler_starter"])
        save_formulation(conn, "broiler_starter", 1000, result)
        assert len(history(conn)) == 1
        # Reopening the database must retain historical records.
        conn.close()
        conn = connect(db)
        assert len(history(conn)) == 1
    finally:
        conn.close()
