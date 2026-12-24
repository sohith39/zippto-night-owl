SELECT
    store_id,
    city,
    CAST(operating_date AS DATE) AS operating_date,

    CAST(
        FLOOR(
            DATE_DIFF(
                'day',
                DATE '2026-09-28',
                CAST(operating_date AS DATE)
            ) / 7
        ) + 1
        AS INTEGER
    ) AS launch_week,

    night_orders,
    gross_gmv,
    total_discount,
    delivery_fees,
    refunded_gmv,
    net_revenue,
    rider_cost,
    packaging_cost,
    variable_contribution,
    fixed_store_cost,
    contribution_margin

FROM store_night_economics

ORDER BY operating_date, store_id;
