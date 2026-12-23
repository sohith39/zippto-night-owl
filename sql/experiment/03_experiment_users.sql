CREATE OR REPLACE VIEW experiment_users AS

WITH customer_outcomes AS (
    SELECT
        customer_id,

        COUNT(*) FILTER (
            WHERE is_night
        ) AS night_orders,

        SUM(gmv) FILTER (
            WHERE is_night
        ) AS night_gmv,

        SUM(discount) FILTER (
            WHERE is_night
        ) AS night_discount,

        SUM(delivery_fee) FILTER (
            WHERE is_night
        ) AS night_delivery_fees,

        SUM(refund_amount) FILTER (
            WHERE is_night
        ) AS night_refunds,

        SUM(variable_cm) FILTER (
            WHERE is_night
        ) AS night_variable_cm,

        COUNT(*) FILTER (
            WHERE NOT is_night
        ) AS day_orders,

        SUM(gmv) FILTER (
            WHERE NOT is_night
        ) AS day_gmv,

        SUM(variable_cm) FILTER (
            WHERE NOT is_night
        ) AS day_variable_cm

    FROM experiment_orders
    GROUP BY customer_id
)

SELECT
    b.*,

    COALESCE(o.night_orders, 0) AS night_orders,

    CASE
        WHEN COALESCE(o.night_orders, 0) > 0 THEN 1
        ELSE 0
    END AS night_converted,

    COALESCE(o.night_gmv, 0) AS night_gmv,
    COALESCE(o.night_discount, 0) AS night_discount,
    COALESCE(o.night_delivery_fees, 0) AS night_delivery_fees,
    COALESCE(o.night_refunds, 0) AS night_refunds,
    COALESCE(o.night_variable_cm, 0) AS night_variable_cm,

    COALESCE(o.day_orders, 0) AS day_orders,
    COALESCE(o.day_gmv, 0) AS day_gmv,
    COALESCE(o.day_variable_cm, 0) AS day_variable_cm

FROM customer_baseline AS b

LEFT JOIN customer_outcomes AS o
    ON b.customer_id = o.customer_id;
