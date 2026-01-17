"""
transform.py
- Cleans and enriches the staging dataset
- Outputs analytics-ready fact table CSV

Assumptions:
- 'availability' is numeric or categorical; we'll map to 1/0
- defect_rates is a % (0-100). If it looks like 0-1, we'll convert to %
"""

from __future__ import annotations
from pathlib import Path
import pandas as pd
import numpy as np

STAGING_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "supply_chain_staging.csv"
PROCESSED_PATH = Path(__file__).resolve().parents[1] / "data" / "processed" / "fact_supply_chain.csv"


EXPECTED_COLS = [
    "product_type",
    "sku",
    "price",
    "availability",
    "number_of_products_sold",
    "revenue_generated",
    "customer_demographics",
    "stock_levels",
    "lead_times",           # may appear as lead_times or lead_time
    "order_quantities",
    "shipping_times",
    "shipping_carriers",
    "shipping_costs",
    "supplier_name",
    "location",
    "lead_time",            # dataset has both Lead time and Lead times; extract.py will make unique if duplicated
    "production_volumes",
    "manufacturing_lead_time",
    "manufacturing_costs",
    "inspection_results",
    "defect_rates",
    "transportation_modes",
    "routes",
    "costs",
]


def _coerce_numeric(df: pd.DataFrame, cols: list[str]) -> None:
    for c in cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")


def _normalize_availability(s: pd.Series) -> pd.Series:
    # handle numeric availability (0/1) or yes/no strings
    if pd.api.types.is_numeric_dtype(s):
        return (s.fillna(0) > 0).astype(int)
    x = s.astype(str).str.strip().str.lower()
    return x.isin(["1", "true", "yes", "y", "available", "in stock", "instock"]).astype(int)


def _normalize_inspection(s: pd.Series) -> pd.Series:
    x = s.astype(str).str.strip().str.lower()
    # Map common values to Pass/Fail/Unknown
    out = pd.Series(np.where(x.isin(["pass", "passed", "ok", "okay", "true", "1"]), "Pass",
                      np.where(x.isin(["fail", "failed", "not ok", "false", "0"]), "Fail", "Unknown")),
                    index=s.index)
    return out


def transform(staging_path: Path = STAGING_PATH, processed_path: Path = PROCESSED_PATH) -> pd.DataFrame:
    df = pd.read_csv(staging_path)

    # --- Column harmonization for the lead time fields ---
    # Dataset lists both "Lead times" and "Lead time". After normalization:
    # - could be lead_times and lead_time, OR lead_time and lead_time_1, etc.
    # We'll pick a "planning lead time" and a "supplier lead time" if both exist.
    lead_candidates = [c for c in df.columns if c.startswith("lead_time")]
    if "lead_times" in df.columns and "lead_time" in df.columns:
        df["lead_time_planning"] = pd.to_numeric(df["lead_times"], errors="coerce")
        df["lead_time_supplier"] = pd.to_numeric(df["lead_time"], errors="coerce")
    elif "lead_times" in df.columns:
        df["lead_time_planning"] = pd.to_numeric(df["lead_times"], errors="coerce")
        df["lead_time_supplier"] = pd.to_numeric(df["lead_times"], errors="coerce")
    elif len(lead_candidates) >= 2:
        df["lead_time_supplier"] = pd.to_numeric(df[lead_candidates[0]], errors="coerce")
        df["lead_time_planning"] = pd.to_numeric(df[lead_candidates[1]], errors="coerce")
    elif len(lead_candidates) == 1:
        df["lead_time_supplier"] = pd.to_numeric(df[lead_candidates[0]], errors="coerce")
        df["lead_time_planning"] = pd.to_numeric(df[lead_candidates[0]], errors="coerce")
    else:
        df["lead_time_supplier"] = np.nan
        df["lead_time_planning"] = np.nan

    # --- Core numeric columns ---
    numeric_cols = [
        "price",
        "number_of_products_sold",
        "revenue_generated",
        "stock_levels",
        "order_quantities",
        "shipping_times",
        "shipping_costs",
        "production_volumes",
        "manufacturing_lead_time",
        "manufacturing_costs",
        "defect_rates",
        "costs",
    ]
    _coerce_numeric(df, numeric_cols)

    # --- Basic cleaning ---
    if "sku" in df.columns:
        df["sku"] = df["sku"].astype(str).str.strip()
        df = df.drop_duplicates(subset=["sku"], keep="first")

    # Availability normalization
    if "availability" in df.columns:
        df["availability_flag"] = _normalize_availability(df["availability"])
    else:
        df["availability_flag"] = 0

    # Inspection normalization
    if "inspection_results" in df.columns:
        df["inspection_result_std"] = _normalize_inspection(df["inspection_results"])
    else:
        df["inspection_result_std"] = "Unknown"

    # Defect rate normalization:
    # If values look like 0-1, treat as fraction and convert to %
    if "defect_rates" in df.columns:
        dr = df["defect_rates"]
        if dr.dropna().between(0, 1).mean() > 0.8:  # most values in 0-1
            df["defect_rate_pct"] = dr * 100.0
        else:
            df["defect_rate_pct"] = dr
    else:
        df["defect_rate_pct"] = np.nan

    # --- Derived business metrics ---
    df["calculated_revenue"] = df["price"] * df["number_of_products_sold"]
    df["revenue_diff"] = df["revenue_generated"] - df["calculated_revenue"]

    df["low_stock_flag"] = np.where(df["stock_levels"] < df["order_quantities"], 1, 0)

    # Shipping delay heuristic: shipping_times > lead_time_planning
    df["shipping_delay_flag"] = np.where(df["shipping_times"] > df["lead_time_planning"], 1, 0)

    # Defect / inspection flags
    df["defect_flag"] = np.where(df["defect_rate_pct"] > 2, 1, 0)
    df["inspection_fail_flag"] = np.where(df["inspection_result_std"].str.lower() == "fail", 1, 0)

    # Total cost and cost efficiency
    df["total_supply_chain_cost"] = (
        df["manufacturing_costs"].fillna(0) + df["shipping_costs"].fillna(0) + df["costs"].fillna(0)
    )
    df["cost_to_revenue_ratio"] = np.where(df["revenue_generated"] > 0,
                                           df["total_supply_chain_cost"] / df["revenue_generated"],
                                           np.nan)

    # --- Select final fact table columns (clean, consistent) ---
    final_cols = [
        "sku",
        "product_type",
        "customer_demographics",
        "supplier_name",
        "location",
        "routes",
        "shipping_carriers",
        "transportation_modes",
        "availability_flag",
        "stock_levels",
        "order_quantities",
        "number_of_products_sold",
        "price",
        "revenue_generated",
        "calculated_revenue",
        "revenue_diff",
        "lead_time_supplier",
        "lead_time_planning",
        "shipping_times",
        "shipping_costs",
        "production_volumes",
        "manufacturing_lead_time",
        "manufacturing_costs",
        "inspection_result_std",
        "defect_rate_pct",
        "defect_flag",
        "inspection_fail_flag",
        "costs",
        "total_supply_chain_cost",
        "cost_to_revenue_ratio",
        "shipping_delay_flag",
        "low_stock_flag",
    ]

    # Keep only columns that exist (for safety)
    final_cols = [c for c in final_cols if c in df.columns]
    fact = df[final_cols].copy()

    processed_path.parent.mkdir(parents=True, exist_ok=True)
    fact.to_csv(processed_path, index=False)
    return fact


if __name__ == "__main__":
    fact = transform()
    print(f"✅ Transformed to fact table with {len(fact):,} rows and {fact.shape[1]} columns: {PROCESSED_PATH}")
