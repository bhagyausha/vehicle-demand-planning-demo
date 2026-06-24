from __future__ import annotations

import io
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT / "src"))

from generate_data import build_synthetic_inputs  # noqa: E402
from optimizer import Scenario, optimize_allocation, build_executive_summary, data_quality_checks  # noqa: E402
from sql_reporting import build_sqlite_connection, run_report_queries  # noqa: E402

st.set_page_config(page_title="EV Demand Planning Mini Case", layout="wide")

st.title("EV Demand Planning Mini Case")
st.caption("Synthetic EMEA vehicle allocation demo - Python, SQL reporting, constraints, plan stability, and data quality checks.")

st.warning(
    "This demo uses fully synthetic data created for portfolio purposes. "
    "It does not use confidential company, employer, or confidential data."
)

with st.sidebar:
    st.header("Scenario controls")
    production_factor = st.slider("Production capacity factor", 0.80, 1.20, 1.00, 0.01)
    logistics_factor = st.slider("Logistics capacity factor", 0.80, 1.20, 1.00, 0.01)
    demand_factor = st.slider("Demand shock factor", 0.85, 1.25, 1.00, 0.01)
    priority_weight = st.slider("Customer / sales priority weight", 0.50, 1.50, 1.00, 0.05)
    finance_weight = st.slider("Financial priority weight", 0.50, 1.50, 1.00, 0.05)
    st.markdown("---")
    st.caption("Designed to mirror the kind of trade-offs a planning team may evaluate: capacity, allocation, gaps, stability, and reporting.")

scenario = Scenario(
    production_capacity_factor=production_factor,
    logistics_capacity_factor=logistics_factor,
    demand_shock_factor=demand_factor,
    priority_weight=priority_weight,
    finance_weight=finance_weight,
)

demand, production, logistics, previous_plan = build_synthetic_inputs()
plan, constraints = optimize_allocation(demand, production, logistics, previous_plan, scenario)
summary = build_executive_summary(plan, constraints)

kpi_cols = st.columns(5)
kpi_cols[0].metric("Forecast demand", f"{summary['total_forecast_demand']:,}")
kpi_cols[1].metric("Allocated units", f"{summary['allocated_units']:,}")
kpi_cols[2].metric("Unmet demand", f"{summary['unmet_demand']:,}")
kpi_cols[3].metric("Allocation rate", f"{summary['allocation_rate']:.1%}")
kpi_cols[4].metric("Binding constraints", f"{summary['binding_constraints']}")

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "Executive view", "Allocation plan", "Constraints & gaps", "SQL reporting", "Data quality", "Role relevance"
])

with tab1:
    st.subheader("What this model does")
    st.markdown(
        """
        This mini case converts forecast demand, confirmed orders, production capacity and logistics capacity into an allocation plan.  
        The model prioritizes customer demand, forecast confidence, sales priority and financial priority while respecting constraints.
        """
    )
    region_summary = (
        plan.groupby("region", as_index=False)[["forecast_demand", "allocated_units", "unmet_demand"]].sum()
    )
    region_summary["allocation_rate"] = (region_summary["allocated_units"] / region_summary["forecast_demand"]).round(3)
    st.bar_chart(region_summary.set_index("region")[["forecast_demand", "allocated_units"]])
    st.dataframe(region_summary.sort_values("unmet_demand", ascending=False), use_container_width=True)

with tab2:
    st.subheader("Optimized allocation plan")
    st.dataframe(plan, use_container_width=True)
    csv = plan.to_csv(index=False).encode("utf-8")
    st.download_button("Download allocation plan CSV", csv, "allocation_plan.csv", "text/csv")

with tab3:
    st.subheader("Constraint utilization")
    st.dataframe(constraints.sort_values(["constraint_type", "capacity_utilization"], ascending=[True, False]), use_container_width=True)
    st.subheader("Largest gaps")
    gap_view = plan.sort_values("unmet_demand", ascending=False).head(12)
    st.dataframe(gap_view[["region", "vehicle_model", "forecast_demand", "allocated_units", "unmet_demand", "allocation_rate", "priority_score"]], use_container_width=True)

with tab4:
    st.subheader("SQL-style reporting summaries")
    conn = build_sqlite_connection(plan, constraints)
    reports = run_report_queries(conn)
    for name, df in reports.items():
        st.markdown(f"**{name}**")
        st.dataframe(df, use_container_width=True)
    st.markdown("**Example SQL logic:**")
    st.code(Path(ROOT / "sql" / "reporting_queries.sql").read_text(), language="sql")

with tab5:
    st.subheader("Data quality checks")
    checks = data_quality_checks(demand, production, logistics, previous_plan)
    st.dataframe(checks, use_container_width=True)
    st.caption("Planning is only useful when inputs are trustworthy. This tab demonstrates basic integrity checks before optimization.")

with tab6:
    st.subheader("Why this is relevant to a Demand Planner role")
    st.markdown(
        """
        - **Python optimization:** Uses a linear programming allocation model with operational constraints.  
        - **SQL reporting:** Summarizes plan gaps, capacity bottlenecks and plan changes.  
        - **Cross-functional logic:** Converts production, logistics, sales and financial priorities into quantitative inputs.  
        - **Plan stability:** Tracks changes versus a previous plan to make replanning visible.  
        - **Data quality:** Includes integrity checks before planning outputs are trusted.  
        - **Synthetic and safe:** Demonstrates thinking without using confidential company data.
        """
    )
