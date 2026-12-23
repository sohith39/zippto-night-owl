CREATE OR REPLACE VIEW order_economics AS

WITH order_costs AS (
    SELECT
        o.*,
        o.gmv - o.discount AS discounted_gmv,

        c.gross_margin_rate,
        c.packaging_cost,

        r.rider_cost_per_order AS rider_cost

    FROM post_launch_orders AS o

    LEFT JOIN rider_costs AS r
        ON o.order_hour = r.hour

    CROSS JOIN cost_parameters AS c
),

order_revenue AS (
    SELECT
        *,
        discounted_gmv * gross_margin_rate AS merchandise_margin,
        rider_cost + packaging_cost AS variable_cost
    FROM order_costs
)

SELECT
    *,

    merchandise_margin + delivery_fee AS net_revenue,

    merchandise_margin + delivery_fee
        - variable_cost AS variable_contribution

FROM order_revenue;
