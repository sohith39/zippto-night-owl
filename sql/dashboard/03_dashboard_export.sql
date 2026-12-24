SELECT
    -- Reporting dimensions
    k.customer_key,
    d.store_id,
    d.city,
    d.order_date,
    d.order_hour,
    d.hour_band,
    d.launch_week,
    d.day_of_week,
    d.is_weekend,
    d.experiment_group,

    -- Commercial metrics
    d.gmv,
    d.discount,
    d.delivery_fee,
    d.refund_amount,
    d.net_gmv,

    -- Financial metrics
    d.merchandise_margin,
    d.net_revenue,
    d.rider_cost,
    d.packaging_cost,
    d.variable_contribution,
    d.allocated_store_cost,
    d.contribution_margin,

    -- Delivery performance
    d.promised_minutes,
    d.delivered_minutes,
    d.delivery_variance,
    d.is_on_time,

    -- Behavioural attributes
    d.promo_applied,
    d.is_refunded

FROM dashboard_orders d

INNER JOIN customer_keys k
    ON d.customer_id = k.customer_id;
