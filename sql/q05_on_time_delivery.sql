SELECT
    hour_band,
    COUNT(*) AS delivered_orders,
    COUNT(*) FILTER (WHERE is_on_time) AS on_time_orders,
    COUNT(*) FILTER (WHERE NOT is_on_time) AS late_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE is_on_time)
        / COUNT(*),
        2
    ) AS on_time_pct
FROM orders
WHERE is_post_launch
GROUP BY hour_band
ORDER BY hour_band;
