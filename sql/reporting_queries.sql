-- 1) Unmet demand by region
SELECT
    region,
    SUM(forecast_demand) AS forecast_demand,
    SUM(allocated_units) AS allocated_units,
    SUM(unmet_demand) AS unmet_demand,
    ROUND(1.0 * SUM(allocated_units) / NULLIF(SUM(forecast_demand), 0), 3) AS allocation_rate
FROM allocation_plan
GROUP BY region
HAVING SUM(unmet_demand) > 0
ORDER BY unmet_demand DESC;

-- 2) Binding production/logistics constraints
SELECT
    constraint_type,
    constraint_name,
    used_capacity,
    available_capacity,
    ROUND(capacity_utilization, 3) AS utilization
FROM constraint_summary
WHERE is_binding = 1
ORDER BY utilization DESC;

-- 3) Largest plan changes versus previous week
SELECT
    region,
    vehicle_model,
    previous_week_plan,
    allocated_units,
    plan_change_vs_previous
FROM allocation_plan
ORDER BY ABS(plan_change_vs_previous) DESC
LIMIT 10;
