SELECT
    customer_id,
    experiment_group,
    city,
    tenure_days,

    -- Historical activity
    pre_orders,
    pre_gmv,
    pre_discount,
    pre_promo_orders,
    previously_active,

    -- Post-launch purchasing activity
    day_orders,
    night_orders,
    day_gmv,
    night_gmv,

    -- Financial contribution
    day_variable_cm,
    night_variable_cm,

    -- Combined customer activity
    day_orders + night_orders AS total_orders,

    day_gmv + night_gmv AS total_gmv,

    day_variable_cm
        + night_variable_cm AS total_variable_cm,

    -- Mutually exclusive customer segments
    CASE
        WHEN day_orders > 0 AND night_orders > 0
            THEN 'Day and night'

        WHEN day_orders > 0 AND night_orders = 0
            THEN 'Day only'

        WHEN day_orders = 0 AND night_orders > 0
            THEN 'Night only'

        ELSE 'Inactive'
    END AS customer_segment,

    -- Night adoption classification
    CASE
        WHEN night_orders > 0
            THEN 'Night customer'
        ELSE 'Non-night customer'
    END AS night_adoption,

    -- Change in daytime purchasing activity.
    -- All pre-launch orders were daytime orders.
    day_orders - pre_orders AS daytime_order_change,

    day_gmv - pre_gmv AS daytime_gmv_change

FROM experiment_users;
