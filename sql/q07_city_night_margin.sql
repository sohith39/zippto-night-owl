WITH city_economics AS (
    SELECT
        city,

        COUNT(DISTINCT store_id) AS stores,
        COUNT(*) AS store_nights,
        SUM(night_orders) AS night_orders,

        SUM(net_revenue) AS net_revenue,
        SUM(rider_cost) AS rider_cost,
        SUM(packaging_cost) AS packaging_cost,

        SUM(variable_contribution) AS variable_contribution,
        SUM(fixed_store_cost) AS fixed_store_cost,
        SUM(contribution_margin) AS total_cm

    FROM store_night_economics
    GROUP BY city
),

city_margins AS (
    SELECT
        *,
        total_cm / NULLIF(night_orders, 0) AS cm_per_order
    FROM city_economics
)

SELECT
    RANK() OVER (
        ORDER BY cm_per_order ASC
    ) AS loss_rank,

    city,
    stores,
    store_nights,
    night_orders,

    ROUND(net_revenue, 2) AS net_revenue,
    ROUND(rider_cost, 2) AS rider_cost,
    ROUND(packaging_cost, 2) AS packaging_cost,
    ROUND(variable_contribution, 2) AS variable_contribution,
    ROUND(fixed_store_cost, 2) AS fixed_store_cost,
    ROUND(total_cm, 2) AS total_cm,
    ROUND(cm_per_order, 2) AS cm_per_order

FROM city_margins
ORDER BY loss_rank, city;
