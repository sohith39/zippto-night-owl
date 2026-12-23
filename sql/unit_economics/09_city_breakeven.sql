WITH city_summary AS (
    SELECT
        city,

        COUNT(*) AS store_nights,

        SUM(night_orders) AS total_orders,

        AVG(night_orders) AS current_demand,

        SUM(variable_contribution)
            / NULLIF(SUM(night_orders), 0) AS variable_cm,

        SUM(fixed_store_cost) AS fixed_cost,

        SUM(variable_contribution) AS total_variable_cm

    FROM store_night_economics

    GROUP BY city
),

breakeven AS (
    SELECT
        *,

        CASE
            WHEN variable_cm > 0 THEN
                (fixed_cost / store_nights) / variable_cm
        END AS breakeven_demand

    FROM city_summary
)

SELECT
    city,

    ROUND(current_demand, 2) AS current_orders_per_night,

    ROUND(variable_cm, 2) AS variable_cm_per_order,

    ROUND(breakeven_demand, 2) AS breakeven_orders_per_night,

    CEIL(breakeven_demand) AS minimum_whole_orders,

    ROUND(
        breakeven_demand - current_demand, 2
    ) AS additional_orders_needed,

    ROUND(
        100.0 * (breakeven_demand / current_demand - 1), 2
    ) AS required_demand_growth_pct,

    ROUND(
        100.0 * total_variable_cm / fixed_cost, 2
    ) AS fixed_cost_recovery_pct

FROM breakeven

ORDER BY required_demand_growth_pct;
