WITH customer_frequency AS (
    SELECT
        customer_id,
        COUNT(*) AS order_count

    FROM filtered_orders

    GROUP BY customer_id
),

customer_metrics AS (
    SELECT
        COUNT(*) AS active_customers,

        COUNT(*) FILTER (
            WHERE order_count >= 2
        ) AS repeat_customers,

        100.0 * COUNT(*) FILTER (
            WHERE order_count >= 2
        ) / NULLIF(COUNT(*), 0) AS repeat_rate_pct

    FROM customer_frequency
),

order_metrics AS (
    SELECT
        COUNT(*) AS delivered_orders,

        SUM(gmv) AS gross_gmv,

        SUM(gmv)
            / NULLIF(COUNT(*), 0) AS aov,

        SUM(contribution_margin) AS total_cm,

        SUM(contribution_margin)
            / NULLIF(COUNT(*), 0) AS cm_per_order,

        COUNT(*) FILTER (
            WHERE is_on_time
        ) AS on_time_orders,

        100.0 * COUNT(*) FILTER (
            WHERE is_on_time
        ) / NULLIF(COUNT(*), 0) AS on_time_pct

    FROM filtered_orders
)

SELECT
    o.delivered_orders,
    o.gross_gmv,
    o.aov,
    o.total_cm,
    o.cm_per_order,
    c.active_customers,
    c.repeat_customers,
    c.repeat_rate_pct,
    o.on_time_orders,
    o.on_time_pct

FROM order_metrics o
CROSS JOIN customer_metrics c;
