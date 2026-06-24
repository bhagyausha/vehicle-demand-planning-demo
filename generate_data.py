"""Synthetic EMEA EV demand-planning data generator.

All values are artificial and created only for portfolio/demo purposes.
No confidential company or operational data is used.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

REGIONS = [
    "Germany", "France", "Netherlands", "Norway", "Sweden",
    "Switzerland", "Austria", "Italy", "Spain", "United Kingdom",
]
MODELS = ["Standard SUV", "Long-Range SUV", "Premium SUV", "Sedan Line"]


def build_synthetic_inputs(seed: int = 42) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Return demand forecast, production capacity, logistics capacity, and previous plan."""
    rng = np.random.default_rng(seed)

    region_weight = {
        "Germany": 1.35,
        "France": 1.05,
        "Netherlands": 0.75,
        "Norway": 0.80,
        "Sweden": 0.70,
        "Switzerland": 0.62,
        "Austria": 0.55,
        "Italy": 0.98,
        "Spain": 0.92,
        "United Kingdom": 1.10,
    }
    model_weight = {
        "Standard SUV": 1.00,
        "Long-Range SUV": 0.82,
        "Premium SUV": 0.36,
        "Sedan Line": 0.72,
    }
    margin_score = {
        "Standard SUV": 74,
        "Long-Range SUV": 82,
        "Premium SUV": 91,
        "Sedan Line": 69,
    }

    rows = []
    for region in REGIONS:
        for model in MODELS:
            base = 180 * region_weight[region] * model_weight[model]
            demand = int(max(25, rng.normal(base, base * 0.10)))
            promised = int(demand * rng.uniform(0.25, 0.55))
            rows.append(
                {
                    "region": region,
                    "vehicle_model": model,
                    "forecast_demand": demand,
                    "confirmed_orders": promised,
                    "forecast_confidence": round(float(rng.uniform(0.72, 0.96)), 2),
                    "customer_priority": int(rng.integers(1, 6)),
                    "financial_priority": margin_score[model],
                    "sales_priority": int(rng.integers(1, 6)),
                }
            )
    demand = pd.DataFrame(rows)

    # Capacity is intentionally lower than total demand to force trade-offs.
    production_capacity = pd.DataFrame(
        [
            {"vehicle_model": "Standard SUV", "weekly_capacity": 1180},
            {"vehicle_model": "Long-Range SUV", "weekly_capacity": 850},
            {"vehicle_model": "Premium SUV", "weekly_capacity": 330},
            {"vehicle_model": "Sedan Line", "weekly_capacity": 700},
        ]
    )

    logistics_capacity = pd.DataFrame(
        [
            {"region": "Germany", "weekly_lane_capacity": 720},
            {"region": "France", "weekly_lane_capacity": 540},
            {"region": "Netherlands", "weekly_lane_capacity": 340},
            {"region": "Norway", "weekly_lane_capacity": 330},
            {"region": "Sweden", "weekly_lane_capacity": 300},
            {"region": "Switzerland", "weekly_lane_capacity": 250},
            {"region": "Austria", "weekly_lane_capacity": 230},
            {"region": "Italy", "weekly_lane_capacity": 490},
            {"region": "Spain", "weekly_lane_capacity": 440},
            {"region": "United Kingdom", "weekly_lane_capacity": 520},
        ]
    )

    previous_rows = []
    for _, row in demand.iterrows():
        previous_rows.append(
            {
                "region": row["region"],
                "vehicle_model": row["vehicle_model"],
                "previous_week_plan": int(max(10, rng.normal(row["forecast_demand"] * 0.82, 18))),
            }
        )
    previous_plan = pd.DataFrame(previous_rows)
    return demand, production_capacity, logistics_capacity, previous_plan


def save_csvs(output_dir: str = "data") -> None:
    demand, production, logistics, previous = build_synthetic_inputs()
    demand.to_csv(f"{output_dir}/synthetic_demand_forecast.csv", index=False)
    production.to_csv(f"{output_dir}/synthetic_production_capacity.csv", index=False)
    logistics.to_csv(f"{output_dir}/synthetic_logistics_capacity.csv", index=False)
    previous.to_csv(f"{output_dir}/synthetic_previous_plan.csv", index=False)


if __name__ == "__main__":
    save_csvs()
