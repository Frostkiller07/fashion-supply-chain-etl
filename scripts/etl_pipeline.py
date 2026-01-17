"""etl_pipeline.py

Orchestrates:
1) Extract -> staging CSV
2) Transform -> processed CSV
3) Load -> MySQL (via SQLAlchemy; SQLite fallback)
4) Create KPI views
5) Run data quality checks (prints results)
"""

from __future__ import annotations
from pathlib import Path

from sqlalchemy import text

from extract import extract
from transform import transform
from load import get_engine, exec_sql_file, init_db, load_fact


SQL_DIR = Path(__file__).resolve().parents[1] / "sql"
VIEWS_SQL = SQL_DIR / "views_kpis.sql"
DQ_SQL_MYSQL = SQL_DIR / "quality_checks.sql"
DQ_SQL_SQLITE = SQL_DIR / "quality_checks_sqlite.sql"


def run_quality_checks(engine, dq_sql: Path) -> None:
    """Run data quality checks and print results.

    Each statement in the file is expected to return columns:
      - check_name
      - status
      - details
    """

    sql_text = dq_sql.read_text(encoding="utf-8")
    statements = [s.strip() for s in sql_text.split(";") if s.strip()]

    print("\n=== Data Quality Checks ===")
    with engine.connect() as conn:
        for stmt in statements:
            row = conn.execute(text(stmt)).mappings().first()
            if not row:
                continue
            print(f"{row['status']}  {row['check_name']}: {row['details']}")


def main() -> None:
    print("🚀 Running Supply Chain ETL...")

    df_raw = extract()
    fact = transform()

    engine = get_engine()

    # Rebuild DB each run (simple). For incremental loads, adjust later.
    init_db(engine)
    total_rows = load_fact(engine)

    exec_sql_file(engine, VIEWS_SQL)
    dq_file = DQ_SQL_SQLITE if engine.dialect.name == "sqlite" else DQ_SQL_MYSQL
    run_quality_checks(engine, dq_file)

    print("\n✅ ETL complete")
    print(f"- DB: {engine.url}")
    print(f"- Fact rows loaded: {total_rows:,}")
    print(f"- Processed CSV: {Path(__file__).resolve().parents[1] / 'data' / 'processed' / 'fact_supply_chain.csv'}")


if __name__ == "__main__":
    main()
