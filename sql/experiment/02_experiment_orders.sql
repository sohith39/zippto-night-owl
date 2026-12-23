CREATE OR REPLACE VIEW experiment_orders AS

SELECT
    o.order_id,
    o.customer_id,
    o.is_night,
    o.launch_week,
    o.gmv,
    o.discount,
    o.delivery_fee,
    o.refund_amount,

    (o.gmv - o.discount) * c.gross_margin_rate
        + o.delivery_fee
        - r.rider_cost_per_order
        - c.packaging_cost AS variable_cm

FROM orders AS o

LEFT JOIN rider_costs AS r
    ON o.order_hour = r.hour

CROSS JOIN experiment_costs AS c

WHERE o.is_post_launch;
