SELECT
    customer_id,
    experiment_group,

    MIN(launch_week) AS cohort_week,

    MAX(launch_week) AS last_active_week,

    COUNT(*) AS active_weeks,

    SUM(night_orders) AS total_night_orders,

    SUM(night_gmv) AS total_night_gmv,

    SUM(night_variable_cm) AS total_night_variable_cm

FROM experiment_weekly

WHERE night_orders > 0

GROUP BY
    customer_id,
    experiment_group;
