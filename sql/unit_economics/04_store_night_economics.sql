CREATE OR REPLACE VIEW store_night_economics AS

SELECT
    c.store_id,
    c.city,
    c.operating_date,

    COALESCE(a.night_orders, 0) AS night_orders,

    COALESCE(a.gross_gmv, 0) AS gross_gmv,
    COALESCE(a.total_discount, 0) AS total_discount,
    COALESCE(a.delivery_fees, 0) AS delivery_fees,
    COALESCE(a.refunded_gmv, 0) AS refunded_gmv,

    COALESCE(a.net_revenue, 0) AS net_revenue,
    COALESCE(a.rider_cost, 0) AS rider_cost,
    COALESCE(a.packaging_cost, 0) AS packaging_cost,

    COALESCE(
        a.variable_contribution, 0
    ) AS variable_contribution,

    c.fixed_store_cost,

    COALESCE(a.variable_contribution, 0)
        - c.fixed_store_cost AS contribution_margin

FROM store_night_calendar AS c

LEFT JOIN night_store_activity AS a
    ON c.store_id = a.store_id
    AND c.operating_date = a.operating_date;
