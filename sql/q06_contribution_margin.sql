WITH period_economics AS (

    SELECT
        'Day' AS hour_band,
        COUNT(*) AS orders,
        SUM(net_revenue) AS net_revenue,
        SUM(rider_cost) AS rider_cost,
        SUM(packaging_cost) AS packaging_cost,
        0 AS fixed_store_cost,
        SUM(variable_contribution) AS contribution_margin

    FROM order_economics
    WHERE NOT is_night

    UNION ALL

    SELECT
        'Night' AS hour_band,
        SUM(night_orders) AS orders,
        SUM(net_revenue) AS net_revenue,
        SUM(rider_cost) AS rider_cost,
        SUM(packaging_cost) AS packaging_cost,
        SUM(fixed_store_cost) AS fixed_store_cost,
        SUM(contribution_margin) AS contribution_margin

    FROM store_night_economics
)

SELECT
    hour_band,
    orders,

    ROUND(net_revenue, 2) AS net_revenue,
    ROUND(rider_cost, 2) AS rider_cost,
    ROUND(packaging_cost, 2) AS packaging_cost,
    ROUND(fixed_store_cost, 2) AS fixed_store_cost,
    ROUND(contribution_margin, 2) AS total_cm,

    ROUND(
        contribution_margin / NULLIF(orders, 0), 2
    ) AS cm_per_order

FROM period_economics
ORDER BY hour_band;
