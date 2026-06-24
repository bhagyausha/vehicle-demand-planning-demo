"""Create an in-memory SQLite database for SQL-style planning reports."""
from __future__ import annotations

import sqlite3
import pandas as pd


def build_sqlite_connection(plan: pd.DataFrame, constraints: pd.DataFrame) -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    plan.to_sql("allocation_plan", conn, index=False, if_exists="replace")
    constraints.to_sql("constraint_summary", conn, index=False, if_exists="replace")
    return conn


def run_report_queries(conn: sqlite3.Connection) -> dict[str, pd.DataFrame]:
    queries = {
        "Unmet demand by region": """
            SELECT region,
                   SUM(forecast_demand) AS forecast_demand,
                   SUM(allocated_units) AS allocated_units,
                   SUM(unmet_demand) AS unmet_demand,
                   ROUND(1.0 * SUM(allocated_units) / NULLIF(SUM(forecast_demand), 0), 3) AS allocation_rate
            FROM allocation_plan
            GROUP BY region
            HAVING SUM(unmet_demand) > 0
            ORDER BY unmet_demand DESC;
        """,
        "Binding constraints": """
            SELECT constraint_type,
                   constraint_name,
                   used_capacity,
                   available_capacity,
                   ROUND(capacity_utilization, 3) AS utilization
            FROM constraint_summary
            WHERE is_binding = 1
            ORDER BY utilization DESC;
        """,
        "Largest plan changes": """
            SELECT region,
                   vehicle_model,
                   previous_week_plan,
                   allocated_units,
                   plan_change_vs_previous
            FROM allocation_plan
            ORDER BY ABS(plan_change_vs_previous) DESC
            LIMIT 10;
        """,
    }
    return {name: pd.read_sql_query(sql, conn) for name, sql in queries.items()}
