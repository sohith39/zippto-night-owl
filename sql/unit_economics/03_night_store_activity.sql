CREATE OR REPLACE VIEW night_store_activity AS

SELECT
    store_id,
    CAST(order_date AS DATE) AS operating_date,

    COUNT(*) AS night_orders,

    SUM(gmv) AS gross_gmv,
    SUM(discount) AS total_discount,
    SUM(delivery_fee) AS delivery_fees,
    SUM(refund_amount) AS refunded_gmv,

    SUM(net_revenue) AS net_revenue,
    SUM(rider_cost) AS rider_cost,
    SUM(packaging_cost) AS packaging_cost,

    SUM(variable_contribution) AS variable_contribution

FROM order_economics

WHERE is_night

GROUP BY
    store_id,
    CAST(order_date AS DATE);
