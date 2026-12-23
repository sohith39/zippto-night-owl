WITH store_summary AS (
    SELECT
        city,
        store_id,

        COUNT(*) AS operating_nights,

        SUM(night_orders) AS total_orders,

        AVG(night_orders) AS avg_orders_per_night,

        SUM(variable_contribution) AS variable_cm,

        SUM(fixed_store_cost) AS fixed_cost,

        SUM(contribution_margin) AS total_cm,

        COUNT(*) FILTER (
            WHERE contribution_margin > 0
        ) AS profitable_nights

    FROM store_night_economics

    GROUP BY city, store_id
)

SELECT
    city,
    store_id,
    operating_nights,
    total_orders,

    ROUND(avg_orders_per_night, 2) AS avg_orders_per_night,

    ROUND(
        variable_cm / NULLIF(total_orders, 0), 2
    ) AS variable_cm_per_order,

    ROUND(fixed_cost, 2) AS fixed_cost,

    ROUND(total_cm, 2) AS total_cm,

    ROUND(
        total_cm / NULLIF(total_orders, 0), 2
    ) AS cm_per_order,

    ROUND(
        100.0 * variable_cm / NULLIF(fixed_cost, 0), 2
    ) AS fixed_cost_recovery_pct,

    profitable_nights,

    ROUND(
        100.0 * profitable_nights / operating_nights, 2
    ) AS profitable_nights_pct

FROM store_summary

ORDER BY total_cm DESC;
