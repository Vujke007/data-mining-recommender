from __future__ import annotations

import json
import random
from pathlib import Path
from typing import List, Dict

import numpy as np
import pandas as pd
from mlxtend.frequent_patterns import fpgrowth, association_rules
from mlxtend.preprocessing import TransactionEncoder

ROOT = Path(__file__).resolve().parent
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
MODELS = ROOT / "models"
DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
MODELS.mkdir(parents=True, exist_ok=True)

RANDOM_SEED = 42
random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)


def generate_demo_transactions(n_orders: int = 450) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Create an Instacart-like demo dataset, so the project runs without Kaggle download."""
    departments = {
        "Voće i povrće": ["Banana", "Jagode", "Borovnice", "Avokado", "Jabuke", "Paradajz", "Spanać", "Limun"],
        "Mliječni proizvodi": ["Mlijeko", "Grčki jogurt", "Čedar sir", "Maslac", "Jaja", "Krem sir", "Mocarela", "Kefir"],
        "Pekara": ["Integralni hljeb", "Đevreci", "Tortilje", "Kroasan", "Pita hljeb"],
        "Ostava": ["Pirinač", "Tjestenina", "Maslinovo ulje", "Kikiriki puter", "Granola", "Med", "Žitarice", "Ovsene pahuljice"],
        "Pića": ["Kafa", "Sok od pomorandže", "Gazirana voda", "Zeleni čaj", "Proteinski napitak"],
        "Smrznuto": ["Smrznuta pica", "Smrznuto bobičasto voće", "Sladoled", "Smrznuto povrće"],
        "Meso i riba": ["Pileća prsa", "Mljevena junetina", "Ćureća prsa", "File lososa"],
        "Grickalice": ["Čips", "Crna čokolada", "Mješavina orašastih plodova", "Krekeri", "Salsa sos"],
        "Lična higijena": ["Pasta za zube", "Šampon", "Sapun", "Dezodorans"],
    }
    products = []
    pid = 1
    for dep, names in departments.items():
        for name in names:
            products.append({"product_id": pid, "product_name": name, "department": dep})
            pid += 1
    product_df = pd.DataFrame(products)

    # Shopping missions create strong co-purchase patterns.
    missions = [
        ["Banana", "Grčki jogurt", "Granola", "Med"],
        ["Mlijeko", "Integralni hljeb", "Jaja", "Maslac"],
        ["Kafa", "Mlijeko", "Đevreci", "Krem sir"],
        ["Tjestenina", "Paradajz", "Mocarela", "Maslinovo ulje"],
        ["Pileća prsa", "Pirinač", "Smrznuto povrće", "Limun"],
        ["Tortilje", "Salsa sos", "Čedar sir", "Avokado"],
        ["Gazirana voda", "Čips", "Crna čokolada"],
        ["Borovnice", "Ovsene pahuljice", "Kikiriki puter", "Proteinski napitak"],
        ["File lososa", "Spanać", "Limun", "Pirinač"],
        ["Ćureća prsa", "Integralni hljeb", "Čedar sir", "Jabuke"],
    ]
    all_products = product_df["product_name"].tolist()
    orders = []
    for order_id in range(1, n_orders + 1):
        mission = random.choice(missions)
        basket = set()
        for item in mission:
            if random.random() < 0.74:
                basket.add(item)
        # Add generic popular items.
        for item in ["Banana", "Mlijeko", "Jaja", "Kafa", "Jabuke"]:
            if random.random() < 0.18:
                basket.add(item)
        # Add random noise.
        for _ in range(random.randint(0, 4)):
            basket.add(random.choice(all_products))
        if len(basket) < 2:
            basket.update(random.sample(all_products, 2))
        for item in basket:
            orders.append({"order_id": order_id, "product_name": item})
    orders_df = pd.DataFrame(orders).merge(product_df, on="product_name", how="left")
    return orders_df, product_df


def load_instacart_or_demo(max_orders: int = 1000) -> tuple[pd.DataFrame, pd.DataFrame, str]:
    """Load real Instacart files if present; otherwise use reproducible demo data."""
    products_path = DATA_RAW / "products.csv"
    prior_path = DATA_RAW / "order_products__prior.csv"
    departments_path = DATA_RAW / "departments.csv"

    if products_path.exists() and prior_path.exists():
        products = pd.read_csv(products_path)
        prior = pd.read_csv(prior_path)
        if departments_path.exists() and "department_id" in products.columns:
            depts = pd.read_csv(departments_path)
            products = products.merge(depts, on="department_id", how="left")
        else:
            products["department"] = "Nepoznato"
        keep_orders = prior["order_id"].drop_duplicates().head(max_orders)
        prior = prior[prior["order_id"].isin(keep_orders)]
        orders = prior.merge(products[["product_id", "product_name", "department"]], on="product_id", how="left")
        source = f"Pravi Instacart uzorak: {len(keep_orders)} narudžbi"
        product_df = products[["product_id", "product_name", "department"]].drop_duplicates()
        return orders[["order_id", "product_name", "department"]], product_df, source

    orders_df, product_df = generate_demo_transactions()
    return orders_df, product_df, "Generisani demo dataset sličan Instacart podacima"


def build_transactions(orders_df: pd.DataFrame) -> List[List[str]]:
    return orders_df.groupby("order_id")["product_name"].apply(lambda s: sorted(set(s.dropna()))).tolist()


def train_fpgrowth(transactions: List[List[str]], min_support: float = 0.015) -> pd.DataFrame:
    te = TransactionEncoder()
    encoded = te.fit(transactions).transform(transactions)
    basket_matrix = pd.DataFrame(encoded, columns=te.columns_)
    itemsets = fpgrowth(basket_matrix, min_support=min_support, use_colnames=True, max_len=3)
    rules = association_rules(itemsets, metric="confidence", min_threshold=0.10)
    if rules.empty:
        return pd.DataFrame(columns=["antecedents", "consequents", "support", "confidence", "lift"])
    rules = rules[rules["lift"] >= 1.05].copy()
    rules["antecedents"] = rules["antecedents"].apply(lambda x: "|".join(sorted(list(x))))
    rules["consequents"] = rules["consequents"].apply(lambda x: "|".join(sorted(list(x))))
    rules = rules[["antecedents", "consequents", "support", "confidence", "lift"]]
    return rules.sort_values(["lift", "confidence"], ascending=False).head(500)


def simulate_margins(product_df: pd.DataFrame) -> pd.DataFrame:
    dep_base = {
        "Voće i povrće": 0.18,
        "Mliječni proizvodi": 0.16,
        "Pekara": 0.22,
        "Ostava": 0.24,
        "Pića": 0.20,
        "Smrznuto": 0.21,
        "Meso i riba": 0.13,
        "Grickalice": 0.27,
        "Lična higijena": 0.32,
        "Nepoznato": 0.18,
    }
    rows = []
    for _, r in product_df.iterrows():
        base = dep_base.get(str(r.get("department", "Nepoznato")), 0.18)
        margin = float(np.clip(np.random.normal(base, 0.035), 0.06, 0.42))
        rows.append({"product_name": r["product_name"], "business_margin": round(margin, 3)})
    return pd.DataFrame(rows)


def train_als_item_similarity(transactions: List[List[str]], products: List[str], factors: int = 12, iterations: int = 3, reg: float = 0.08, alpha: float = 12.0) -> pd.DataFrame:
    """Small implicit-feedback ALS implementation for educational use."""
    product_to_idx = {p: i for i, p in enumerate(products)}
    n_users = len(transactions)
    n_items = len(products)
    X = np.zeros((n_users, n_items), dtype=np.float32)
    for u, basket in enumerate(transactions):
        for item in basket:
            if item in product_to_idx:
                X[u, product_to_idx[item]] = 1.0

    rng = np.random.default_rng(RANDOM_SEED)
    U = 0.01 * rng.normal(size=(n_users, factors)).astype(np.float32)
    V = 0.01 * rng.normal(size=(n_items, factors)).astype(np.float32)
    I = np.eye(factors, dtype=np.float32)

    P = (X > 0).astype(np.float32)
    C = 1.0 + alpha * X

    for _ in range(iterations):
        VtV = V.T @ V
        for u in range(n_users):
            Cu = np.diag(C[u])
            A = VtV + V.T @ (Cu - np.eye(n_items)) @ V + reg * I
            b = V.T @ Cu @ P[u]
            U[u] = np.linalg.solve(A, b)

        UtU = U.T @ U
        for i in range(n_items):
            Ci = np.diag(C[:, i])
            A = UtU + U.T @ (Ci - np.eye(n_users)) @ U + reg * I
            b = U.T @ Ci @ P[:, i]
            V[i] = np.linalg.solve(A, b)

    norms = np.linalg.norm(V, axis=1, keepdims=True) + 1e-9
    Vn = V / norms
    sim = Vn @ Vn.T
    rows = []
    for i, p in enumerate(products):
        order = np.argsort(-sim[i])
        count = 0
        for j in order:
            if i == j:
                continue
            rows.append({"basket_product": p, "recommended_product": products[j], "als_score": round(float(sim[i, j]), 4)})
            count += 1
            if count >= 10:
                break
    return pd.DataFrame(rows)


def main():
    orders_df, product_df, source = load_instacart_or_demo()
    product_df = product_df.drop_duplicates("product_name").sort_values("product_name").reset_index(drop=True)
    transactions = build_transactions(orders_df)

    orders_df.to_csv(DATA_PROCESSED / "transactions_long.csv", index=False)
    pd.DataFrame({"order_id": range(1, len(transactions)+1), "items": ["|".join(t) for t in transactions]}).to_csv(DATA_PROCESSED / "transactions.csv", index=False)

    rules = train_fpgrowth(transactions)
    margins = simulate_margins(product_df)
    als_recs = train_als_item_similarity(transactions, product_df["product_name"].tolist())

    rules.to_csv(MODELS / "association_rules.csv", index=False)
    margins.to_csv(MODELS / "product_margins.csv", index=False)
    product_df.to_csv(MODELS / "product_catalog.csv", index=False)
    als_recs.to_csv(MODELS / "als_recommendations.csv", index=False)

    metrics = {
        "data_source": source,
        "orders": int(orders_df["order_id"].nunique()),
        "products": int(product_df["product_name"].nunique()),
        "association_rules": int(len(rules)),
        "avg_basket_size": round(float(orders_df.groupby("order_id").size().mean()), 2),
        "top_rule_lift": round(float(rules["lift"].max()), 3) if len(rules) else None,
        "top_rule_confidence": round(float(rules["confidence"].max()), 3) if len(rules) else None,
        "als_pairs": int(len(als_recs)),
    }
    (MODELS / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Training complete.")
    print(json.dumps(metrics, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
