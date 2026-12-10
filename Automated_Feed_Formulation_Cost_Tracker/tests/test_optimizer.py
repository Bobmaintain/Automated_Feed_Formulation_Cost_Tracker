from pathlib import Path
import pytest
from feedcost.data import load_ingredients, load_specifications
from feedcost.optimizer import formulate_least_cost

ROOT = Path(__file__).resolve().parents[1]

def test_starter_formulation_is_feasible_and_balanced():
    ingredients = load_ingredients(ROOT / "data/ingredients.csv")
    specs = load_specifications(ROOT / "data/specifications.json")
    spec = specs["broiler_starter"]
    result = formulate_least_cost(ingredients, spec)
    assert sum(row["kg"] for row in result["ingredients"]) == pytest.approx(1000, abs=0.01)
    assert result["total_cost_usd"] > 0
    assert result["cost_per_ton_usd"] == pytest.approx(result["total_cost_usd"])
    n = result["nutrients"]
    assert 20 <= n["crude_protein_pct"] <= 23
    assert n["metabolizable_energy_kcal_kg"] >= 2950
    assert 0.80 <= n["calcium_pct"] <= 1.05
    assert n["available_phosphorus_pct"] >= 0.40
    assert n["lysine_pct"] >= 1.10
    assert n["methionine_pct"] >= 0.45
    assert n["crude_fiber_pct"] <= 5.5

def test_grower_formulation_is_feasible():
    ingredients = load_ingredients(ROOT / "data/ingredients.csv")
    specs = load_specifications(ROOT / "data/specifications.json")
    result = formulate_least_cost(ingredients, specs["broiler_grower"])
    assert sum(row["kg"] for row in result["ingredients"]) == pytest.approx(1000, abs=0.01)

def test_invalid_batch_rejected():
    ingredients = load_ingredients(ROOT / "data/ingredients.csv")
    with pytest.raises(ValueError):
        formulate_least_cost(ingredients, {"batch_kg": 0, "nutrients": {}})
