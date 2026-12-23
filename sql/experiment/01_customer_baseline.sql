CREATE OR REPLACE VIEW customer_baseline AS

WITH historical_orders AS (
    SELECT
        customer_id,

        COUNT(*) AS pre_orders,

        SUM(gmv) AS pre_gmv,

        SUM(discount) AS pre_discount,

        COUNT(*) FILTER (
            WHERE promo_applied
        ) AS pre_promo_orders

    FROM orders

    WHERE NOT is_post_launch

    GROUP BY customer_id
)

SELECT
    a.customer_id,
    a.experiment_group,
    c.city,

    DATE_DIFF(
        'day',
        CAST(c.signup_date AS DATE),
        CAST(a.assigned_at AS DATE)
    ) AS tenure_days,

    COALESCE(h.pre_orders, 0) AS pre_orders,
    COALESCE(h.pre_gmv, 0) AS pre_gmv,
    COALESCE(h.pre_discount, 0) AS pre_discount,
    COALESCE(h.pre_promo_orders, 0) AS pre_promo_orders,

    CASE
        WHEN h.pre_orders IS NULL THEN 0
        ELSE 1
    END AS previously_active

FROM assignments AS a

LEFT JOIN customers AS c
    ON a.customer_id = c.customer_id

LEFT JOIN historical_orders AS h
    ON a.customer_id = h.customer_id;
