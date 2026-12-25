WITH customer_activity AS (

    SELECT
        c.customer_id,
        c.experiment_group,
        c.cohort_week,

        w.launch_week
            - c.cohort_week AS weeks_since_first_order,

        w.night_orders,

        CASE
            WHEN w.night_orders > 0 THEN 1
            ELSE 0
        END AS retained

    FROM night_cohorts c

    INNER JOIN experiment_weekly w
        ON c.customer_id = w.customer_id

    WHERE w.launch_week >= c.cohort_week
)

SELECT
    experiment_group,
    weeks_since_first_order,

    COUNT(*) AS eligible_customers,

    SUM(retained) AS retained_customers,

    ROUND(
        100.0 * AVG(retained),
        4
    ) AS retention_pct,

    ROUND(
        AVG(night_orders),
        4
    ) AS orders_per_eligible_customer

FROM customer_activity

GROUP BY
    experiment_group,
    weeks_since_first_order

ORDER BY
    weeks_since_first_order,
    experiment_group;
