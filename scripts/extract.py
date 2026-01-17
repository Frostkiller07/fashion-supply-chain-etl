"""
extract.py
- Reads raw CSV
- Standardizes column names (lower_snake_case)
- Writes a standardized staging CSV
"""

from __future__ import annotations
from pathlib import Path
import pandas as pd
import re

RAW_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "supply_chain_raw.csv"
STAGING_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "supply_chain_staging.csv"


def to_snake(s: str) -> str:
    s = s.strip().lower()
    s = re.sub(r"[^\w\s]", "", s)          # remove punctuation
    s = re.sub(r"\s+", "_", s)             # spaces -> _
    s = re.sub(r"_+", "_", s)
    return s


def make_unique(cols: list[str]) -> list[str]:
    """Ensure column names are unique (handles duplicate labels like 'lead_time' vs 'lead_time')."""
    seen = {}
    out = []
    for c in cols:
        if c not in seen:
            seen[c] = 0
            out.append(c)
        else:
            seen[c] += 1
            out.append(f"{c}_{seen[c]}")
    return out


def extract(raw_path: Path = RAW_PATH, staging_path: Path = STAGING_PATH) -> pd.DataFrame:
    df = pd.read_csv(raw_path)
    normalized = [to_snake(c) for c in df.columns]
    df.columns = make_unique(normalized)

    staging_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(staging_path, index=False)
    return df


if __name__ == "__main__":
    df = extract()
    print(f"✅ Extracted {len(df):,} rows and {df.shape[1]} columns to staging: {STAGING_PATH}")
