"""load.py

Database layer for the Supply Chain ETL.

This project originally loaded into a local SQLite file using the `sqlite3`
module. To migrate to MySQL without changing the ETL/business logic, we:

1) Use SQLAlchemy to create a DB engine (SQLite or MySQL)
2) Execute the same schema DDL
3) Load the processed fact table with pandas `to_sql`

Configure the database using the `DATABASE_URL` environment variable.

Examples:
  - MySQL:  mysql+pymysql://user:pass@localhost:3306/supply_chain
  - SQLite (fallback): sqlite:////path/to/supply_chain.db
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine


PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Fallback SQLite path (kept for local/dev convenience)
DB_PATH = PROJECT_ROOT / "supply_chain.db"

PROCESSED_PATH = PROJECT_ROOT / "data" / "processed" / "fact_supply_chain.csv"
SCHEMA_SQL_MYSQL = PROJECT_ROOT / "sql" / "schema.sql"
SCHEMA_SQL_SQLITE = PROJECT_ROOT / "sql" / "schema_sqlite.sql"


def get_database_url() -> str:
    """Return the configured DB URL.

    If DATABASE_URL is not set, fall back to a local SQLite file.
    """

    url = os.getenv("DATABASE_URL")
    if url and url.strip():
        return url.strip()
    # SQLAlchemy expects 4 slashes for absolute paths on Unix.
    return f"sqlite:///{DB_PATH}"


def get_engine(database_url: str | None = None) -> Engine:
    """Create a SQLAlchemy engine for the given database URL."""

    url = database_url or get_database_url()

    # Pool pre-ping helps avoid stale MySQL connections.
    # Future: tune pool sizes for prod workloads.
    return create_engine(url, pool_pre_ping=True, future=True)


def _split_sql_statements(sql_text: str) -> list[str]:
    """Split a SQL file into executable statements.

    This is a simple splitter that works for our DDL/DML files (no stored
    procedures with internal semicolons).
    """

    statements: list[str] = []
    buff: list[str] = []
    for line in sql_text.splitlines():
        stripped = line.strip()
        # Skip full-line comments
        if stripped.startswith("--") or stripped == "":
            continue
        buff.append(line)
        if stripped.endswith(";"):
            stmt = "\n".join(buff).strip().rstrip(";")
            if stmt:
                statements.append(stmt)
            buff = []
    # trailing statement without semicolon
    tail = "\n".join(buff).strip().rstrip(";")
    if tail:
        statements.append(tail)
    return statements


def exec_sql_file(engine: Engine, sql_file: Path) -> None:
    """Execute a .sql file statement-by-statement."""

    sql_text = sql_file.read_text(encoding="utf-8")
    statements = _split_sql_statements(sql_text)
    if not statements:
        return
    with engine.begin() as conn:
        for stmt in statements:
            conn.execute(text(stmt))


def init_db(engine: Engine | None = None, schema_sql: Path | None = None) -> None:
    """(Re)create schema objects.

    If schema_sql is not provided, choose a schema file based on the DB dialect.
    """

    engine = engine or get_engine()
    if schema_sql is None:
        schema_sql = SCHEMA_SQL_MYSQL if engine.dialect.name != "sqlite" else SCHEMA_SQL_SQLITE
    exec_sql_file(engine, schema_sql)


def load_fact(
    engine: Engine | None = None,
    processed_path: Path = PROCESSED_PATH,
    table: str = "fact_supply_chain",
) -> int:
    """Load the processed CSV into the fact table.

    Returns total row count in the table after load.
    """

    engine = engine or get_engine()
    df = pd.read_csv(processed_path)

    # Use multi-row inserts where supported.
    # `method="multi"` works well for MySQL via pymysql.
    df.to_sql(table, engine, if_exists="append", index=False, method="multi")

    with engine.connect() as conn:
        total = conn.execute(text(f"SELECT COUNT(*) AS n FROM {table}")).scalar_one()
    return int(total)


if __name__ == "__main__":
    eng = get_engine()
    init_db(eng)
    n = load_fact(eng)
    print(f"✅ Loaded fact table. Total rows now: {n:,}")
