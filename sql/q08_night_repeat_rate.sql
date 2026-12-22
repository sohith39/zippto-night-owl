WITH night_customers AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM orders
    WHERE is_post_launch
        AND is_night
    GROUP BY customer_id
)

SELECT
    COUNT(*) AS total_night_customers,

    COUNT(*) FILTER (
        WHERE night_orders = 1
    ) AS single_order_customers,

    COUNT(*) FILTER (
        WHERE night_orders >= 2
    ) AS repeat_customers,

    ROUND(
        100.0 * COUNT(*) FILTER (WHERE night_orders >= 2)
        / NULLIF(COUNT(*), 0),
        2
    ) AS night_repeat_rate_pct

FROM night_customers;
