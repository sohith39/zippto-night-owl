WITH customer_activity AS (

    SELECT
        customer_id,
        experiment_group,

        SUM(night_orders) AS total_night_orders,

        COUNT(*) FILTER (
            WHERE night_orders > 0
        ) AS active_night_weeks,

        SUM(
            CASE
                WHEN launch_week BETWEEN 1 AND 4
                THEN night_orders
                ELSE 0
            END
        ) AS early_night_orders,

        SUM(
            CASE
                WHEN launch_week BETWEEN 5 AND 8
                THEN night_orders
                ELSE 0
            END
        ) AS late_night_orders,

        COUNT(*) FILTER (
            WHERE launch_week BETWEEN 5 AND 8
              AND night_orders > 0
        ) AS late_active_weeks,

        MAX(
            CASE
                WHEN launch_week BETWEEN 7 AND 8
                 AND night_orders > 0
                THEN 1
                ELSE 0
            END
        ) AS active_final_two_weeks,

        MAX(
            CASE
                WHEN launch_week = 8
                 AND night_orders > 0
                THEN 1
                ELSE 0
            END
        ) AS active_final_week

    FROM experiment_weekly

    GROUP BY
        customer_id,
        experiment_group
)

SELECT
    *,

    CASE
        WHEN active_night_weeks >= 2
        THEN 1 ELSE 0
    END AS multiweek_customer,

    CASE
        WHEN active_night_weeks >= 4
        THEN 1 ELSE 0
    END AS four_week_customer,

    CASE
        WHEN early_night_orders > 0
         AND late_night_orders > 0
        THEN 1 ELSE 0
    END AS active_both_periods,

    CASE
        WHEN late_night_orders > 0
        THEN 1 ELSE 0
    END AS active_final_four_weeks,

    late_night_orders / 4.0
        AS late_weekly_frequency

FROM customer_activity;
