import argparse, json
from .config import DEFAULT_DB, INGREDIENTS_CSV, SPECIFICATIONS_JSON
from .data import load_ingredients, load_specifications
from .database import connect, record_prices, save_formulation, history
from .optimizer import formulate_least_cost

def main():
    parser = argparse.ArgumentParser(description="Feed formulation and ingredient cost tracker")
    parser.add_argument("--ration", default="broiler_starter", help="Ration key in specifications.json")
    parser.add_argument("--batch-kg", type=float, help="Override specification batch size")
    parser.add_argument("--db", default=str(DEFAULT_DB))
    parser.add_argument("--ingredients", default=str(INGREDIENTS_CSV))
    parser.add_argument("--specs", default=str(SPECIFICATIONS_JSON))
    args = parser.parse_args()

    ingredients = load_ingredients(args.ingredients)
    specs = load_specifications(args.specs)
    if args.ration not in specs:
        raise SystemExit(f"Unknown ration '{args.ration}'. Available: {', '.join(specs)}")
    spec = dict(specs[args.ration])
    spec["name"] = args.ration
    if args.batch_kg is not None:
        spec["batch_kg"] = args.batch_kg

    conn = connect(args.db)
    try:
        record_prices(conn, ingredients, source="local_csv")
        result = formulate_least_cost(ingredients, spec)
        formulation_id = save_formulation(conn, args.ration, spec["batch_kg"], result)
        result["formulation_id"] = formulation_id
        print(json.dumps(result, indent=2))
        print("\nRecent formulation history:")
        for row in history(conn):
            print(row)
    finally:
        conn.close()

if __name__ == "__main__":
    main()
