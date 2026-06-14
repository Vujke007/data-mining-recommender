from __future__ import annotations

from pathlib import Path
import tempfile

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
import plotly.express as px
import networkx as nx
from pyvis.network import Network

from utils.recommender import RecommendationConfig, load_artifacts, load_metrics, recommend_products

ROOT = Path(__file__).resolve().parent
MODELS = ROOT / "models"

st.set_page_config(page_title="Sistem preporuke proizvoda", page_icon="🛒", layout="wide")

st.title("🛒 Sistem preporuke: Šta još da kupim?")
st.caption("FP-Growth asocijativna pravila + ALS collaborative filtering + business margin + MMR diversity")

@st.cache_data(show_spinner=False)
def cached_artifacts():
    return load_artifacts(MODELS)

@st.cache_data(show_spinner=False)
def cached_metrics():
    return load_metrics(MODELS)

try:
    artifacts = cached_artifacts()
except FileNotFoundError:
    st.error("Model fajlovi nisu pronađeni. Pokreni: python train_model.py")
    st.stop()

metrics = cached_metrics()
products = artifacts["products"].sort_values("product_name")
rules = artifacts["rules"].copy()

with st.sidebar:
    st.header("Podešavanja")
    min_lift = st.slider("Minimalni lift", 1.0, 5.0, 1.15, 0.05)
    min_conf = st.slider("Minimalna confidence", 0.05, 0.90, 0.10, 0.05)
    top_n = st.slider("Broj preporuka", 3, 12, 8, 1)
    mmr_lambda = st.slider("MMR balans: relevantnost ↔ diversity", 0.30, 0.95, 0.72, 0.01)

    st.divider()
    st.subheader("Podaci i modeli")
    st.write(f"Izvor: **{metrics.get('data_source', 'N/A')}**")
    st.write(f"Narudžbi: **{metrics.get('orders', 'N/A')}**")
    st.write(f"Proizvoda: **{metrics.get('products', 'N/A')}**")
    st.write(f"Pravila: **{metrics.get('association_rules', 'N/A')}**")
    st.write(f"ALS parova: **{metrics.get('als_pairs', 'N/A')}**")

col1, col2 = st.columns([1.1, 1])

with col1:
    st.subheader("1) Korpa kupca")
    default_items = [p for p in ["Banana", "Grčki jogurt"] if p in products["product_name"].values]
    basket = st.multiselect(
        "Izaberi proizvode koji su već u korpi:",
        options=products["product_name"].tolist(),
        default=default_items,
        placeholder="Npr. Banana, Mlijeko, Kafa...",
    )

    config = RecommendationConfig(top_n=top_n, min_lift=min_lift, min_confidence=min_conf, mmr_lambda=mmr_lambda)
    recs = recommend_products(basket, artifacts, config)

    st.subheader("2) Preporuke u realnom vremenu")
    if recs.empty:
        st.warning("Nema dovoljno jakih preporuka za izabranu korpu. Smanji lift/confidence ili izaberi još proizvoda.")
    else:
        display = recs.copy()
        display["confidence"] = display["confidence"].apply(lambda x: "" if pd.isna(x) else f"{x:.0%}")
        display["lift"] = display["lift"].apply(lambda x: "" if pd.isna(x) else f"{x:.2f}")
        display["margin"] = display["margin"].apply(lambda x: f"{x:.1%}" if not pd.isna(x) else "")
        st.dataframe(
            display.rename(columns={
                "rank": "Rank",
                "recommended_product": "Preporučeni proizvod",
                "department": "Kategorija",
                "score": "Skor",
                "confidence": "Confidence",
                "lift": "Lift",
                "margin": "Marža",
                "source": "Model",
                "explanation": "Objašnjenje",
            }),
            hide_index=True,
            use_container_width=True,
        )

with col2:
    st.subheader("3) Zašto baš te preporuke?")
    if not recs.empty:
        for _, r in recs.head(5).iterrows():
            st.markdown(f"**#{int(r['rank'])} {r['recommended_product']}**")
            st.write(r["explanation"])
    else:
        st.info("Objašnjenja će se prikazati kada postoje preporuke.")

st.divider()

chart_col1, chart_col2 = st.columns(2)
with chart_col1:
    st.subheader("Business vrijednost preporuka")
    if not recs.empty:
        fig = px.bar(recs, x="recommended_product", y="score", hover_data=["department", "source"], title="Finalni hybrid skor")
        fig.update_layout(xaxis_title="Proizvod", yaxis_title="Skor", xaxis_tickangle=-30)
        st.plotly_chart(fig, use_container_width=True)

with chart_col2:
    st.subheader("Kategorijska raznovrsnost")
    if not recs.empty:
        dep_counts = recs["department"].value_counts().reset_index()
        dep_counts.columns = ["department", "count"]
        fig2 = px.pie(dep_counts, names="department", values="count", title="MMR smanjuje dupliranje istih kategorija")
        st.plotly_chart(fig2, use_container_width=True)

st.divider()
st.subheader("4) Interaktivni network graph pravila")
st.caption("Čvorovi su proizvodi, a veze su asocijativna pravila. Deblja veza = veći lift/confidence.")

basket_set = set(basket)
if basket:
    def split_items(v):
        return [x for x in str(v).split("|") if x]

    graph_rules = []
    for _, r in rules.iterrows():
        ants = set(split_items(r["antecedents"]))
        cons = set(split_items(r["consequents"]))
        if ants & basket_set or cons & basket_set:
            if float(r["lift"]) >= min_lift:
                graph_rules.append((ants, cons, float(r["confidence"]), float(r["lift"]), float(r["support"])))
    graph_rules = sorted(graph_rules, key=lambda x: x[3] * x[2], reverse=True)[:35]

    if graph_rules:
        net = Network(height="600px", width="100%", directed=True, notebook=False, bgcolor="#ffffff", cdn_resources="in_line")
        net.repulsion(node_distance=140, central_gravity=0.18, spring_length=170, spring_strength=0.04)
        added = set()
        for ants, cons, conf, lift, support in graph_rules:
            for a in ants:
                if a not in added:
                    net.add_node(a, label=a, color="#FFD166" if a in basket_set else "#8ECAE6", size=24 if a in basket_set else 16)
                    added.add(a)
            for c in cons:
                if c not in added:
                    net.add_node(c, label=c, color="#06D6A0", size=18)
                    added.add(c)
            for a in ants:
                for c in cons:
                    if a != c:
                        net.add_edge(a, c, value=max(lift, 1), title=f"support={support:.3f}, confidence={conf:.0%}, lift={lift:.2f}")
        html_path = Path(tempfile.gettempdir()) / "recommender_network.html"
        html = net.generate_html()
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html)
        components.html(html, height=650, scrolling=True)
    else:
        st.info("Nema dovoljno pravila za network graph pri trenutnim filterima.")
else:
    st.info("Izaberi bar jedan proizvod za network graph.")

st.divider()
with st.expander("Pregled svih asocijativnih pravila"):
    rules_view = rules.copy().sort_values(["lift", "confidence"], ascending=False)
    st.dataframe(rules_view.head(200), use_container_width=True, hide_index=True)
