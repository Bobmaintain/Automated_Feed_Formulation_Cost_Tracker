from dataclasses import dataclass

@dataclass(frozen=True)
class Ingredient:
    name: str
    price_per_kg_usd: float
    crude_protein_pct: float
    metabolizable_energy_kcal_kg: float
    calcium_pct: float
    available_phosphorus_pct: float
    lysine_pct: float
    methionine_pct: float
    crude_fiber_pct: float
    min_inclusion_pct: float = 0.0
    max_inclusion_pct: float = 100.0

    def validate(self):
        if not self.name.strip():
            raise ValueError("Ingredient name cannot be empty")
        numeric = [self.price_per_kg_usd, self.crude_protein_pct,
                   self.metabolizable_energy_kcal_kg, self.calcium_pct,
                   self.available_phosphorus_pct, self.lysine_pct,
                   self.methionine_pct, self.crude_fiber_pct,
                   self.min_inclusion_pct, self.max_inclusion_pct]
        if any(v < 0 for v in numeric):
            raise ValueError(f"Negative ingredient value: {self.name}")
        if self.price_per_kg_usd <= 0:
            raise ValueError(f"Price must be greater than zero: {self.name}")
        if self.min_inclusion_pct > self.max_inclusion_pct:
            raise ValueError(f"Minimum inclusion exceeds maximum: {self.name}")
