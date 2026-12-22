SELECT
    hour_band,
    COUNT(*) AS delivered_orders,
    COUNT(*) FILTER (WHERE is_refunded) AS refunded_orders,
    ROUND(SUM(gmv), 2) AS gross_gmv,
    ROUND(SUM(refund_amount), 2) AS refunded_gmv,
    ROUND(
        100.0 * SUM(refund_amount)
        / NULLIF(SUM(gmv), 0),
        2
    ) AS refund_rate_pct
FROM orders
WHERE is_post_launch
GROUP BY hour_band
ORDER BY hour_band;
