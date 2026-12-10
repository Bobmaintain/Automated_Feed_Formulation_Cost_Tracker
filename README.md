# Automated Feed Formulation & Cost Intelligence Platform

A Python-based least-cost feed formulation and ingredient cost tracking project.

## What is included

- A least-cost linear optimisation model using `scipy.optimize.linprog`.
- Nutrient constraints for crude protein, metabolizable energy, calcium, available phosphorus, lysine, methionine and crude fibre.
- Ingredient inclusion minimum/maximum bounds.
- SQLite tables for ingredient price observations, formulations and formulation line items.
- Idempotent ingredient price upserts; existing history is never dropped.
- A command-line interface, optional Streamlit dashboard and automated tests.
- Clear separation between ingredient data, ration specifications, optimisation and persistence.

## Important data-quality notice

The included ingredient prices and nutrient analyses are **illustrative demonstration values**, not live market quotations or a commercially approved feed formula. The project does not claim to fetch live commodity prices. Update `data/ingredients.csv` with current supplier quotations and laboratory/authoritative nutrient analyses. Validate ration specifications with a qualified animal nutritionist and applicable local standards before production use.

## Project structure

```text
.
├── app.py
├── data/
│   ├── ingredients.csv
│   └── specifications.json
├── src/feedcost/
│   ├── config.py
│   ├── data.py
│   ├── database.py
│   ├── models.py
│   ├── optimizer.py
│   └── cli.py
├── tests/
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.10+
- pip
- Internet is not required to run the optimisation once dependencies are installed.

## Windows installation

Open PowerShell in the extracted project directory:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev,dashboard]"
```

If PowerShell blocks activation, run `.venv\Scripts\python.exe` directly instead.

## Run a formulation

```powershell
feedcost --ration broiler_starter
feedcost --ration broiler_grower --batch-kg 500
```

Alternative without installing the command:

```powershell
$env:PYTHONPATH="src"
python -m feedcost.cli --ration broiler_starter
```

The first successful run creates `feedcost.db` and stores ingredient prices and the formulation. Subsequent runs preserve history.

## Launch dashboard

```powershell
streamlit run app.py
```

## Run tests

```powershell
pytest -q
```

## Ingredient input format

`data/ingredients.csv` stores prices in USD/kg, nutrient values on an as-fed percentage basis except metabolizable energy (kcal/kg), and minimum/maximum inclusion percentages. Keep column names unchanged when editing the file.

## Add a ration specification

Add an entry to `data/specifications.json`. Supported nutrient keys:

- `crude_protein_pct`
- `metabolizable_energy_kcal_kg`
- `calcium_pct`
- `available_phosphorus_pct`
- `lysine_pct`
- `methionine_pct`
- `crude_fiber_pct`

Each nutrient can have a `min`, `max`, or both. The model minimises ingredient purchase cost subject to batch mass, nutrient constraints and ingredient inclusion bounds. This is a linear model; it does not currently include nonlinear digestibility, amino-acid availability, pellet quality, enzyme matrices, anti-nutritional factors, or least-cost constraints for every micronutrient.

## Database

SQLite database tables:

- `ingredient_prices`: dated ingredient prices with source and uniqueness protection.
- `formulations`: saved batch-level formulation summary.
- `formulation_items`: ingredient-level inclusion and cost detail.

No table is dropped during normal operation. Back up `feedcost.db` before manual database maintenance.

## Data source roadmap

The current reference data source is the editable local CSV. A future API connector should only be added when a documented commodity/supplier API provides actual ingredient prices, units, geography, currency, timestamps and licensing terms. Exchange rates must be handled as currency conversion only—not as commodity-price observations.

## Disclaimer

This is an engineering and educational decision-support prototype, not veterinary, nutritional, regulatory, or commercial feed manufacturing advice. Validate all inputs and output formulas before use.
