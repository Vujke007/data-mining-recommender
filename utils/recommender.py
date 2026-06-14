from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Dict, Tuple
import json
import math

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODELS_DIR = PROJECT_ROOT / "models"


@dataclass
class RecommendationConfig:
    top_n: int = 8
    min_lift: float = 1.15
    min_confidence: float = 0.10
    mmr_lambda: float = 0.72
    weight_rules: float = 0.68
    weight_als: float = 0.32


def _split_items(value: object) -> List[str]:
    if pd.isna(value):
        return []
    if isinstance(value, (list, tuple, set)):
        return [str(x) for x in value]
    return [x for x in str(value).split("|") if x]


def load_artifacts(models_dir: Path = MODELS_DIR) -> Dict[str, pd.DataFrame]:
    """Load all precomputed project artifacts used by the Streamlit app."""
    artifacts = {
        "products": pd.read_csv(models_dir / "product_catalog.csv"),
        "rules": pd.read_csv(models_dir / "association_rules.csv"),
        "margins": pd.read_csv(models_dir / "product_margins.csv"),
        "als": pd.read_csv(models_dir / "als_recommendations.csv"),
    }
    return artifacts


def _normalise(series: pd.Series) -> pd.Series:
    series = pd.to_numeric(series, errors="coerce").fillna(0)
    mn, mx = float(series.min()), float(series.max())
    if math.isclose(mx, mn):
        return pd.Series(np.ones(len(series)), index=series.index)
    return (series - mn) / (mx - mn)


def _category_similarity(a: str, b: str, category_map: Dict[str, str]) -> float:
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    ca, cb = category_map.get(a, ""), category_map.get(b, "")
    if ca and ca == cb:
        return 0.62
    # light textual similarity for very similar product names
    ta, tb = set(a.lower().split()), set(b.lower().split())
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb) * 0.3


def apply_mmr(candidates: pd.DataFrame, category_map: Dict[str, str], top_n: int, lambda_: float) -> pd.DataFrame:
    """Maximal Marginal Relevance: keeps strong recommendations, but avoids near-duplicates."""
    if candidates.empty:
        return candidates

    candidates = candidates.sort_values("score", ascending=False).reset_index(drop=True)
    selected_indices: List[int] = []
    available = list(candidates.index)

    while available and len(selected_indices) < top_n:
        best_idx = None
        best_value = -10**9
        for idx in available:
            product = candidates.loc[idx, "recommended_product"]
            relevance = float(candidates.loc[idx, "score"])
            if not selected_indices:
                redundancy = 0.0
            else:
                redundancy = max(
                    _category_similarity(product, candidates.loc[s, "recommended_product"], category_map)
                    for s in selected_indices
                )
            mmr_value = lambda_ * relevance - (1 - lambda_) * redundancy
            if mmr_value > best_value:
                best_value = mmr_value
                best_idx = idx
        selected_indices.append(best_idx)
        available.remove(best_idx)

    out = candidates.loc[selected_indices].copy()
    out["rank"] = range(1, len(out) + 1)
    return out.sort_values("rank")


def recommend_products(
    basket: Iterable[str],
    artifacts: Dict[str, pd.DataFrame] | None = None,
    config: RecommendationConfig | None = None,
) -> pd.DataFrame:
    """Return hybrid FP-Growth + ALS recommendations for the selected basket."""
    if artifacts is None:
        artifacts = load_artifacts()
    if config is None:
        config = RecommendationConfig()

    basket_set = {str(x) for x in basket if str(x).strip()}
    if not basket_set:
        return pd.DataFrame(columns=[
            "rank", "recommended_product", "department", "score", "confidence", "lift", "margin", "source", "explanation"
        ])

    rules = artifacts["rules"].copy()
    products = artifacts["products"].copy()
    margins = artifacts["margins"].copy()
    als = artifacts["als"].copy()

    product_to_category = dict(zip(products["product_name"], products["department"]))
    margin_map = dict(zip(margins["product_name"], margins["business_margin"]))

    rows: List[Dict[str, object]] = []

    # 1) Association rules: antecedent must be a subset of the basket.
    for _, r in rules.iterrows():
        antecedents = set(_split_items(r.get("antecedents")))
        consequents = set(_split_items(r.get("consequents")))
        if not antecedents or not consequents:
            continue
        if not antecedents.issubset(basket_set):
            continue
        for item in consequents:
            if item in basket_set:
                continue
            lift = float(r.get("lift", 0))
            conf = float(r.get("confidence", 0))
            if lift < config.min_lift or conf < config.min_confidence:
                continue
            rows.append({
                "recommended_product": item,
                "department": product_to_category.get(item, "Other"),
                "support": float(r.get("support", 0)),
                "confidence": conf,
                "lift": lift,
                "margin": float(margin_map.get(item, 0.12)),
                "rule_text": " + ".join(sorted(antecedents)),
                "source": "FP-Growth rule",
                "explanation": f"Kupci koji kupe {' + '.join(sorted(antecedents))} kupe {item} u {conf:.0%} slučajeva (lift {lift:.2f}).",
            })

    rule_df = pd.DataFrame(rows)
    if not rule_df.empty:
        rule_df["rule_score"] = (
            0.42 * _normalise(rule_df["confidence"]) +
            0.30 * _normalise(rule_df["lift"]) +
            0.18 * _normalise(rule_df["margin"]) +
            0.10 * _normalise(rule_df["support"])
        ) * config.weight_rules
    else:
        rule_df = pd.DataFrame(columns=["recommended_product", "department", "support", "confidence", "lift", "margin", "rule_text", "source", "explanation", "rule_score"])

    # 2) ALS collaborative filtering: item-item similarity from latent factors.
    als_rows: List[Dict[str, object]] = []
    als_sub = als[als["basket_product"].isin(basket_set)].copy()
    for _, r in als_sub.iterrows():
        item = str(r["recommended_product"])
        if item in basket_set:
            continue
        sim = float(r.get("als_score", 0))
        als_rows.append({
            "recommended_product": item,
            "department": product_to_category.get(item, "Other"),
            "support": np.nan,
            "confidence": np.nan,
            "lift": np.nan,
            "margin": float(margin_map.get(item, 0.12)),
            "rule_text": str(r["basket_product"]),
            "source": "ALS collaborative filtering",
            "explanation": f"ALS model: proizvod je sličan kupovnim obrascima za {r['basket_product']} (latentni skor {sim:.2f}).",
            "als_score_raw": sim,
        })

    als_df = pd.DataFrame(als_rows)
    if not als_df.empty:
        als_df["als_score"] = (
            0.72 * _normalise(als_df["als_score_raw"]) +
            0.28 * _normalise(als_df["margin"])
        ) * config.weight_als
    else:
        als_df = pd.DataFrame(columns=["recommended_product", "department", "support", "confidence", "lift", "margin", "rule_text", "source", "explanation", "als_score"])

    combined = pd.concat([rule_df, als_df], ignore_index=True, sort=False)
    if combined.empty:
        return combined

    combined["rule_score"] = combined.get("rule_score", 0).fillna(0)
    combined["als_score"] = combined.get("als_score", 0).fillna(0)
    combined["score"] = combined["rule_score"] + combined["als_score"]

    # Merge duplicate recommendations, preserving the strongest explanation and showing hybrid source when applicable.
    agg_rows = []
    for product, g in combined.groupby("recommended_product", as_index=False):
        g = g.sort_values("score", ascending=False)
        best = g.iloc[0].to_dict()
        best["score"] = float(g["score"].sum())
        sources = sorted(set(g["source"].dropna()))
        best["source"] = "Hybrid: FP-Growth + ALS" if len(sources) > 1 else sources[0]
        explanations = list(dict.fromkeys(g["explanation"].dropna().astype(str).tolist()))
        best["explanation"] = explanations[0]
        if len(explanations) > 1:
            best["explanation"] += " | Dodatno: " + explanations[1]
        agg_rows.append(best)

    final = pd.DataFrame(agg_rows)
    final = final[final["recommended_product"].isin(products["product_name"])]
    final = apply_mmr(final, product_to_category, config.top_n, config.mmr_lambda)

    cols = ["rank", "recommended_product", "department", "score", "confidence", "lift", "margin", "source", "explanation"]
    for c in cols:
        if c not in final.columns:
            final[c] = np.nan
    final["score"] = final["score"].round(3)
    final["margin"] = final["margin"].round(3)
    return final[cols]


def load_metrics(models_dir: Path = MODELS_DIR) -> Dict[str, object]:
    path = models_dir / "metrics.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))
