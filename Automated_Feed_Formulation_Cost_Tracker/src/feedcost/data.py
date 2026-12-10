import csv, json
from pathlib import Path
from .models import Ingredient

def load_ingredients(path):
    ingredients = []
    with Path(path).open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            ingredient = Ingredient(
                name=row["ingredient"].strip(),
                price_per_kg_usd=float(row["price_per_kg_usd"]),
                crude_protein_pct=float(row["crude_protein_pct"]),
                metabolizable_energy_kcal_kg=float(row["metabolizable_energy_kcal_kg"]),
                calcium_pct=float(row["calcium_pct"]),
                available_phosphorus_pct=float(row["available_phosphorus_pct"]),
                lysine_pct=float(row["lysine_pct"]),
                methionine_pct=float(row["methionine_pct"]),
                crude_fiber_pct=float(row["crude_fiber_pct"]),
                min_inclusion_pct=float(row.get("min_inclusion_pct") or 0),
                max_inclusion_pct=float(row.get("max_inclusion_pct") or 100),
            )
            ingredient.validate()
            ingredients.append(ingredient)
    if not ingredients:
        raise ValueError("Ingredient file contains no ingredients")
    names = [i.name.casefold() for i in ingredients]
    if len(names) != len(set(names)):
        raise ValueError("Ingredient names must be unique")
    return ingredients

def load_specifications(path):
    with Path(path).open(encoding="utf-8") as f:
        return json.load(f)
