SELECT
    hour_band,

    COUNT(*) AS delivered_orders,

    ROUND(SUM(refund_amount), 2) AS refunded_gmv,

    ROUND(
        SUM(contribution_margin), 2
    ) AS original_cm,

    ROUND(
        SUM(refund_amount * gross_margin_rate), 2
    ) AS estimated_margin_reduction,

    ROUND(
        SUM(
            contribution_margin
            - refund_amount * gross_margin_rate
        ), 2
    ) AS adjusted_cm,

    ROUND(
        AVG(contribution_margin), 2
    ) AS original_cm_per_order,

    ROUND(
        AVG(
            contribution_margin
            - refund_amount * gross_margin_rate
        ), 2
    ) AS adjusted_cm_per_order

FROM allocated_order_economics

GROUP BY hour_band
ORDER BY hour_band;
