SELECT
    -- Identification
    f.order_id,
    f.customer_id,
    f.store_id,
    f.city,

    -- Reporting dimensions
    CAST(f.order_date AS DATE) AS order_date,
    f.order_hour,
    f.hour_band,
    f.is_night,
    f.launch_week,
    o.day_of_week,
    o.is_weekend,

    -- Experiment assignment
    e.experiment_group,

    -- Commercial performance
    f.gmv,
    f.discount,
    f.delivery_fee,
    f.refund_amount,
    f.net_gmv,
    f.discounted_gmv,

    -- Revenue and cost components
    f.merchandise_margin,
    f.net_revenue,
    f.rider_cost,
    f.packaging_cost,
    f.variable_cost,
    f.variable_contribution,
    f.allocated_store_cost,
    f.contribution_margin,

    -- Delivery performance
    o.promised_minutes,
    o.delivered_minutes,
    o.delivery_variance,
    o.is_on_time,

    -- Customer behaviour
    o.promo_applied,
    o.is_refunded

FROM financial_orders f

LEFT JOIN orders o
    ON f.order_id = o.order_id

LEFT JOIN experiment_users e
    ON f.customer_id = e.customer_id;
