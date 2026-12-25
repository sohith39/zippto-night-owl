WITH cohort_activity AS (

    SELECT
        c.customer_id,
        c.experiment_group,
        c.cohort_week,

        w.launch_week,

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
    cohort_week,
    weeks_since_first_order,

    COUNT(*) AS eligible_customers,

    SUM(retained) AS retained_customers,

    SUM(night_orders) AS night_orders,

    ROUND(
        100.0 * AVG(retained),
        2
    ) AS retention_pct

FROM cohort_activity

GROUP BY
    cohort_week,
    weeks_since_first_order

ORDER BY
    cohort_week,
    weeks_since_first_order;
