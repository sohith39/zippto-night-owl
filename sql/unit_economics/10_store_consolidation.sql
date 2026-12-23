WITH city_baseline AS (
    SELECT
        city,
        COUNT(DISTINCT store_id) AS current_stores,
        COUNT(DISTINCT operating_date) AS operating_nights,
        SUM(night_orders) AS total_orders,
        SUM(variable_contribution) AS variable_cm,
        SUM(contribution_margin) AS current_cm

    FROM store_night_economics
    GROUP BY city
),

store_options AS (
    SELECT *
    FROM (VALUES (4), (3), (2), (1)) AS s(retained_stores)
),

demand_options AS (
    SELECT *
    FROM (VALUES (1.0), (0.9), (0.8), (0.7))
        AS d(demand_retention)
)

SELECT
    b.city,
    s.retained_stores,

    ROUND(
        d.demand_retention * 100, 0
    ) AS demand_retained_pct,

    ROUND(
        b.total_orders * d.demand_retention
        / (s.retained_stores * b.operating_nights), 2
    ) AS orders_per_store_night,

    ROUND(b.current_cm, 2) AS current_cm,

    ROUND(
        b.variable_cm * d.demand_retention
        - s.retained_stores * b.operating_nights
        * c.night_store_cost, 2
    ) AS projected_cm

FROM city_baseline AS b
CROSS JOIN store_options AS s
CROSS JOIN demand_options AS d
CROSS JOIN cost_parameters AS c

ORDER BY
    b.city,
    s.retained_stores DESC,
    d.demand_retention DESC;
