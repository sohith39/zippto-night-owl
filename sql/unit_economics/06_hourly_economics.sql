SELECT
    order_hour,
    hour_band,

    COUNT(*) AS orders,

    ROUND(AVG(gmv), 2) AS aov,

    ROUND(AVG(net_revenue), 2) AS revenue_per_order,

    ROUND(AVG(rider_cost), 2) AS rider_cost,

    ROUND(AVG(packaging_cost), 2) AS packaging_cost,

    ROUND(
        AVG(allocated_store_cost), 2
    ) AS store_cost_per_order,

    ROUND(
        AVG(variable_contribution), 2
    ) AS variable_cm_per_order,

    ROUND(
        AVG(contribution_margin), 2
    ) AS cm_per_order,

    ROUND(
        SUM(contribution_margin), 2
    ) AS total_cm

FROM allocated_order_economics

GROUP BY order_hour, hour_band
ORDER BY order_hour;
