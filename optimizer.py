"""Constraint-aware allocation model for the EV Demand Planning Mini Case.

The model uses linear programming to allocate synthetic demand to constrained production
and logistics capacity. It is designed to show planning logic, reporting structure,
and trade-off thinking rather than to represent any company internal systems.
"""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np
import pandas as pd
from scipy.optimize import linprog


@dataclass(frozen=True)
class Scenario:
    production_capacity_factor: float = 1.0
    logistics_capacity_factor: float = 1.0
    demand_shock_factor: float = 1.0
    priority_weight: float = 1.0
    finance_weight: float = 1.0


def apply_scenario(
    demand: pd.DataFrame,
    production: pd.DataFrame,
    logistics: pd.DataFrame,
    scenario: Scenario,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    demand = demand.copy()
    production = production.copy()
    logistics = logistics.copy()

    demand["forecast_demand"] = np.ceil(demand["forecast_demand"] * scenario.demand_shock_factor).astype(int)
    demand["confirmed_orders"] = np.minimum(demand["confirmed_orders"], demand["forecast_demand"])
    production["weekly_capacity"] = np.floor(production["weekly_capacity"] * scenario.production_capacity_factor).astype(int)
    logistics["weekly_lane_capacity"] = np.floor(logistics["weekly_lane_capacity"] * scenario.logistics_capacity_factor).astype(int)
    return demand, production, logistics


def score_demand_rows(demand: pd.DataFrame, scenario: Scenario) -> pd.Series:
    """Create a business-priority score per unit.

    Higher scores represent stronger allocation priority: confirmed customer demand,
    forecast confidence, sales priority, and financial priority.
    """
    confirmed_ratio = demand["confirmed_orders"] / demand["forecast_demand"].clip(lower=1)
    score = (
        2.4 * confirmed_ratio
        + 1.7 * demand["forecast_confidence"]
        + scenario.priority_weight * 0.30 * demand["customer_priority"]
        + scenario.priority_weight * 0.20 * demand["sales_priority"]
        + scenario.finance_weight * 0.035 * demand["financial_priority"]
    )
    return score.round(4)


def optimize_allocation(
    demand: pd.DataFrame,
    production: pd.DataFrame,
    logistics: pd.DataFrame,
    previous_plan: pd.DataFrame,
    scenario: Scenario | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Run linear programming allocation and return allocation plan and summary."""
    if scenario is None:
        scenario = Scenario()
    demand, production, logistics = apply_scenario(demand, production, logistics, scenario)
    work = demand.merge(previous_plan, on=["region", "vehicle_model"], how="left")
    work["previous_week_plan"] = work["previous_week_plan"].fillna(0).astype(int)
    work["priority_score"] = score_demand_rows(work, scenario)

    n = len(work)
    c = -work["priority_score"].to_numpy(dtype=float)  # linprog minimizes

    # x_i <= forecast_demand_i
    bounds = [(0, float(v)) for v in work["forecast_demand"]]

    a_ub = []
    b_ub = []

    for model, cap in production.set_index("vehicle_model")["weekly_capacity"].items():
        row = (work["vehicle_model"] == model).astype(float).to_numpy()
        a_ub.append(row)
        b_ub.append(float(cap))

    for region, cap in logistics.set_index("region")["weekly_lane_capacity"].items():
        row = (work["region"] == region).astype(float).to_numpy()
        a_ub.append(row)
        b_ub.append(float(cap))

    result = linprog(c, A_ub=np.array(a_ub), b_ub=np.array(b_ub), bounds=bounds, method="highs")
    if not result.success:
        raise RuntimeError(f"Optimization failed: {result.message}")

    work["allocated_units"] = np.floor(result.x + 1e-6).astype(int)
    work["unmet_demand"] = (work["forecast_demand"] - work["allocated_units"]).clip(lower=0).astype(int)
    work["allocation_rate"] = (work["allocated_units"] / work["forecast_demand"].clip(lower=1)).round(3)
    work["plan_change_vs_previous"] = work["allocated_units"] - work["previous_week_plan"]
    work["absolute_plan_change"] = work["plan_change_vs_previous"].abs()

    production_used = (
        work.groupby("vehicle_model", as_index=False)["allocated_units"].sum()
        .merge(production, on="vehicle_model", how="left")
        .rename(columns={"allocated_units": "used_capacity"})
    )
    production_used["unused_capacity"] = production_used["weekly_capacity"] - production_used["used_capacity"]
    production_used["capacity_utilization"] = (production_used["used_capacity"] / production_used["weekly_capacity"].clip(lower=1)).round(3)
    production_used["constraint_type"] = "production"
    production_used = production_used.rename(columns={"vehicle_model": "constraint_name", "weekly_capacity": "available_capacity"})

    logistics_used = (
        work.groupby("region", as_index=False)["allocated_units"].sum()
        .merge(logistics, on="region", how="left")
        .rename(columns={"allocated_units": "used_capacity"})
    )
    logistics_used["unused_capacity"] = logistics_used["weekly_lane_capacity"] - logistics_used["used_capacity"]
    logistics_used["capacity_utilization"] = (logistics_used["used_capacity"] / logistics_used["weekly_lane_capacity"].clip(lower=1)).round(3)
    logistics_used["constraint_type"] = "logistics"
    logistics_used = logistics_used.rename(columns={"region": "constraint_name", "weekly_lane_capacity": "available_capacity"})

    constraints = pd.concat(
        [
            production_used[["constraint_type", "constraint_name", "used_capacity", "available_capacity", "unused_capacity", "capacity_utilization"]],
            logistics_used[["constraint_type", "constraint_name", "used_capacity", "available_capacity", "unused_capacity", "capacity_utilization"]],
        ],
        ignore_index=True,
    )
    constraints["is_binding"] = constraints["capacity_utilization"] >= 0.985

    cols = [
        "region", "vehicle_model", "forecast_demand", "confirmed_orders", "allocated_units", "unmet_demand",
        "allocation_rate", "previous_week_plan", "plan_change_vs_previous", "priority_score", "forecast_confidence",
        "customer_priority", "sales_priority", "financial_priority",
    ]
    return work[cols].sort_values(["region", "vehicle_model"]).reset_index(drop=True), constraints


def build_executive_summary(plan: pd.DataFrame, constraints: pd.DataFrame) -> dict[str, float | int]:
    total_demand = int(plan["forecast_demand"].sum())
    allocated = int(plan["allocated_units"].sum())
    unmet = int(plan["unmet_demand"].sum())
    allocation_rate = round(allocated / max(total_demand, 1), 3)
    plan_stability = round(1 - (plan["absolute_plan_change"].sum() / max(plan["previous_week_plan"].sum(), 1)), 3) if "absolute_plan_change" in plan else None
    binding_constraints = int(constraints["is_binding"].sum())
    high_gap_rows = int((plan["allocation_rate"] < 0.75).sum())
    return {
        "total_forecast_demand": total_demand,
        "allocated_units": allocated,
        "unmet_demand": unmet,
        "allocation_rate": allocation_rate,
        "binding_constraints": binding_constraints,
        "low_allocation_segments": high_gap_rows,
    }


def data_quality_checks(demand: pd.DataFrame, production: pd.DataFrame, logistics: pd.DataFrame, previous_plan: pd.DataFrame) -> pd.DataFrame:
    checks = []
    datasets = {
        "demand_forecast": demand,
        "production_capacity": production,
        "logistics_capacity": logistics,
        "previous_plan": previous_plan,
    }
    for name, df in datasets.items():
        checks.append({"check": f"{name}: no missing values", "status": "PASS" if df.isna().sum().sum() == 0 else "FAIL"})
        numeric = df.select_dtypes(include=["number"])
        checks.append({"check": f"{name}: no negative numeric values", "status": "PASS" if (numeric < 0).sum().sum() == 0 else "FAIL"})
    demand_keys = demand[["region", "vehicle_model"]].duplicated().sum()
    previous_keys = previous_plan[["region", "vehicle_model"]].duplicated().sum()
    checks.append({"check": "demand: unique region/model keys", "status": "PASS" if demand_keys == 0 else "FAIL"})
    checks.append({"check": "previous_plan: unique region/model keys", "status": "PASS" if previous_keys == 0 else "FAIL"})
    return pd.DataFrame(checks)
