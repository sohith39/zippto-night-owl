SELECT
    hour_band,
    COUNT(*) AS delivered_orders,
    ROUND(SUM(gmv), 2) AS gross_gmv,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM orders
WHERE is_post_launch
GROUP BY hour_band
ORDER BY hour_band;
