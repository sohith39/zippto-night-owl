WITH group_frequency AS (
    SELECT
        experiment_group,
        COUNT(*) AS assigned_users,
        SUM(night_orders) AS total_night_orders,
        AVG(night_orders) AS orders_per_user

    FROM experiment_users
    GROUP BY experiment_group
),

control_baseline AS (
    SELECT
        orders_per_user AS control_frequency

    FROM group_frequency
    WHERE experiment_group = 'control'
)

SELECT
    g.experiment_group,
    g.assigned_users,
    g.total_night_orders,

    ROUND(g.orders_per_user, 6) AS orders_per_assigned_user,

    ROUND(
        100.0 * (g.orders_per_user - c.control_frequency)
        / NULLIF(c.control_frequency, 0),
        2
    ) AS lift_pct

FROM group_frequency AS g

CROSS JOIN control_baseline AS c

ORDER BY g.experiment_group;
