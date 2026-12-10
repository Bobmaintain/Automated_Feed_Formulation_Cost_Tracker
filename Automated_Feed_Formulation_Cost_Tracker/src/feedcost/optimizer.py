from scipy.optimize import linprog

NUTRIENT_FIELDS = {
    "crude_protein_pct": "crude_protein_pct",
    "metabolizable_energy_kcal_kg": "metabolizable_energy_kcal_kg",
    "calcium_pct": "calcium_pct",
    "available_phosphorus_pct": "available_phosphorus_pct",
    "lysine_pct": "lysine_pct",
    "methionine_pct": "methionine_pct",
    "crude_fiber_pct": "crude_fiber_pct",
}

def formulate_least_cost(ingredients, specification):
    """Solve a least-cost linear programme. Inclusion bounds are percentages of batch."""
    if not ingredients:
        raise ValueError("At least one ingredient is required")
    batch = float(specification.get("batch_kg", 1000))
    if batch <= 0:
        raise ValueError("batch_kg must be greater than zero")
    costs = [i.price_per_kg_usd for i in ingredients]
    bounds = [(i.min_inclusion_pct / 100 * batch,
               i.max_inclusion_pct / 100 * batch) for i in ingredients]
    # Nutrient values are weighted averages; percentage nutrients are converted to
    # kg nutrient per kg feed by dividing by 100. Energy remains kcal/kg.
    A_ub, b_ub = [], []
    for nutrient, limits in specification["nutrients"].items():
        if nutrient not in NUTRIENT_FIELDS:
            raise ValueError(f"Unsupported nutrient in specification: {nutrient}")
        values = [getattr(i, NUTRIENT_FIELDS[nutrient]) for i in ingredients]
        scale = 1.0 if nutrient == "metabolizable_energy_kcal_kg" else 0.01
        coeff = [v * scale for v in values]
        if "min" in limits:
            A_ub.append([-v for v in coeff])
            b_ub.append(-float(limits["min"]) * scale * batch)
        if "max" in limits:
            A_ub.append(coeff)
            b_ub.append(float(limits["max"]) * scale * batch)
    result = linprog(c=costs, A_ub=A_ub or None, b_ub=b_ub or None,
                     A_eq=[[1.0] * len(ingredients)], b_eq=[batch],
                     bounds=bounds, method="highs")
    if not result.success:
        raise RuntimeError(f"No feasible least-cost formulation: {result.message}")
    rows = []
    for ingredient, kg in zip(ingredients, result.x):
        if kg > 1e-6:
            rows.append({
                "ingredient": ingredient.name,
                "kg": round(float(kg), 4),
                "inclusion_pct": round(float(kg / batch * 100), 4),
                "price_per_kg_usd": ingredient.price_per_kg_usd,
                "line_cost_usd": round(float(kg * ingredient.price_per_kg_usd), 4)
            })
    total_cost = float(sum(r["line_cost_usd"] for r in rows))
    nutrient_results = {}
    for nutrient in specification["nutrients"]:
        values = [getattr(i, NUTRIENT_FIELDS[nutrient]) for i in ingredients]
        nutrient_results[nutrient] = sum(v * kg for v, kg in zip(values, result.x)) / batch
    return {
        "ration_name": specification.get("name", "custom_ration"),
        "batch_kg": batch,
        "total_cost_usd": round(total_cost, 4),
        "cost_per_kg_usd": round(total_cost / batch, 6),
        "cost_per_ton_usd": round(total_cost / batch * 1000, 4),
        "ingredients": rows,
        "nutrients": {k: round(v, 5) for k, v in nutrient_results.items()},
        "solver_status": result.message,
    }
