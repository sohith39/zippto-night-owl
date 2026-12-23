CREATE OR REPLACE VIEW experiment_weekly AS

WITH experiment_weeks AS (
    SELECT launch_week
    FROM GENERATE_SERIES(1, 8) AS weeks(launch_week)
),

customer_weeks AS (
    SELECT
        a.customer_id,
        a.experiment_group,
        w.launch_week

    FROM assignments AS a
    CROSS JOIN experiment_weeks AS w
),

weekly_orders AS (
    SELECT
        customer_id,
        launch_week,

        COUNT(*) AS night_orders,

        SUM(gmv) AS night_gmv,

        SUM(variable_cm) AS night_variable_cm

    FROM experiment_orders

    WHERE is_night

    GROUP BY customer_id, launch_week
)

SELECT
    c.customer_id,
    c.experiment_group,
    c.launch_week,

    COALESCE(o.night_orders, 0) AS night_orders,
    COALESCE(o.night_gmv, 0) AS night_gmv,
    COALESCE(o.night_variable_cm, 0) AS night_variable_cm,

    CASE
        WHEN COALESCE(o.night_orders, 0) > 0 THEN 1
        ELSE 0
    END AS weekly_active

FROM customer_weeks AS c

LEFT JOIN weekly_orders AS o
    ON c.customer_id = o.customer_id
    AND c.launch_week = o.launch_week;
