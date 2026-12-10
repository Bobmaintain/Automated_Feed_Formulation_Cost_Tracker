import json
import streamlit as st
from feedcost.data import load_ingredients, load_specifications
from feedcost.optimizer import formulate_least_cost
from feedcost.database import connect, record_prices, save_formulation, history
from feedcost.config import DEFAULT_DB, INGREDIENTS_CSV, SPECIFICATIONS_JSON

st.set_page_config(page_title="FeedCost Intelligence", page_icon="🌾", layout="wide")
st.title("🌾 FeedCost Intelligence")
st.caption("Least-cost livestock feed formulation and ingredient cost tracking")
ingredients = load_ingredients(INGREDIENTS_CSV)
specs = load_specifications(SPECIFICATIONS_JSON)
ration = st.selectbox("Ration specification", list(specs))
batch = st.number_input("Batch size (kg)", min_value=1.0, value=float(specs[ration].get("batch_kg",1000)))
st.info("The bundled ingredient prices and nutrient values are illustrative starter data. Replace them with verified supplier quotes and locally appropriate nutrient analyses before using a formulation commercially.")
if st.button("Optimise least-cost formulation", type="primary"):
    spec = dict(specs[ration]); spec["name"] = ration; spec["batch_kg"] = batch
    result = formulate_least_cost(ingredients, spec)
    conn = connect(DEFAULT_DB)
    try:
        record_prices(conn, ingredients, source="local_csv")
        fid = save_formulation(conn, ration, batch, result)
    finally:
        conn.close()
    st.success(f"Formulation saved (ID {fid})")
    a,b,c = st.columns(3)
    a.metric("Batch cost", f"${result['total_cost_usd']:,.2f}")
    b.metric("Cost per kg", f"${result['cost_per_kg_usd']:.4f}")
    c.metric("Cost per tonne", f"${result['cost_per_ton_usd']:,.2f}")
    st.subheader("Ingredient inclusion")
    st.dataframe(result["ingredients"], use_container_width=True)
    st.subheader("Calculated nutrient profile")
    st.json(result["nutrients"])
st.subheader("Saved formulation history")
conn = connect(DEFAULT_DB)
try:
    rows = history(conn)
finally:
    conn.close()
if rows:
    st.dataframe([dict(zip(["date","ration","batch_kg","total_cost_usd","cost_per_kg_usd"],r)) for r in rows], use_container_width=True)
else:
    st.write("No formulations saved yet.")
