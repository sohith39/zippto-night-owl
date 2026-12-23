CREATE OR REPLACE VIEW allocated_order_economics AS

WITH allocated_costs AS (
    SELECT
        o.*,

        CASE
            WHEN o.is_night THEN
                s.fixed_store_cost / NULLIF(s.night_orders, 0)
            ELSE 0
        END AS allocated_store_cost

    FROM order_economics AS o

    LEFT JOIN store_night_economics AS s
        ON o.store_id = s.store_id
        AND CAST(o.order_date AS DATE) = s.operating_date
        AND o.is_night
)

SELECT
    *,
    variable_contribution - allocated_store_cost
        AS contribution_margin

FROM allocated_costs;
