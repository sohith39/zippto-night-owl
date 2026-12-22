SELECT
    COUNT(*) AS total_orders,
    COUNT(*) FILTER (WHERE is_night) AS night_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE is_night)
        / COUNT(*),
        2
    ) AS night_share_pct
FROM orders
WHERE is_post_launch;
