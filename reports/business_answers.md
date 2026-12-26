# Zippto Night Owl · Business answers

Night covers 00:00–03:59 IST. Launch was 28 September 2026. Q1 covers 16 weeks. Q10–11 use raw rows.
Run `notebooks/08_business_answers.ipynb` to rebuild the DuckDB views from the original data.

| ID | Question | Answer | SQL |
|---|---|---|---|
| Q01 | How many delivered orders are there after cleaning (all 16 weeks)? | 316,981 delivered orders | [Query](#q01) |
| Q02 | What is the net GMV (GMV minus refunds) by city since launch? Rank the cities. | 1. Bengaluru ₹3,21,23,771.74 · 2. Mumbai ₹2,91,64,027.49 · 3. Gurugram ₹1,70,17,372.66 · 4. Hyderabad ₹1,68,15,852.52 | [Query](#q02) |
| Q03 | What share of orders since launch are night orders (%)? | 16.89% (29,343 of 173,726) | [Query](#q03) |
| Q04 | What is the average order value (GMV) of night orders and of day orders since launch? | Day ₹575.30 · Night ₹475.08 | [Query](#q04) |
| Q05 | What is the on-time % (delivered within the promised minutes) for night and for day orders since launch? | Day 66.58% · Night 80.31% | [Query](#q05) |
| Q06 | What is the contribution margin per order for night and for day orders since launch (net revenue after discounts, minus rider cost, packaging and night store cost, including store-nights with no orders)? | Day ₹97.17 · Night −₹21.52 | [Query](#q06) |
| Q07 | Which city has the most negative contribution margin per night order? | Hyderabad · −₹52.14 per night order | [Query](#q07) |
| Q08 | What is the night repeat rate: of customers with at least one night order since launch, what % placed 2 or more? | 85.72% (7,687 of 8,968) | [Query](#q08) |
| Q09 | What is the refund rate (refunded GMV as % of GMV) for night and for day orders since launch? | Day 1.81% · Night 2.72% | [Query](#q09) |
| Q10 | How many duplicate order rows did you remove? | 3,702 excess rows | [Query](#q10) |
| Q11 | How many raw rows have timestamps stamped in UTC? | 102,224 UTC rows | [Query](#q11) |
| Q12 | Experiment: how many night orders per assigned user did the free-delivery group and the control group place since launch, and what is the % lift? | Free delivery 0.746706 · Control 0.650129 · Lift +14.85% | [Query](#q12) |

## Q01

How many delivered orders are there after cleaning (all 16 weeks)?

**316,981 delivered orders**

```sql
SELECT
    COUNT(*) AS delivered_orders
FROM orders;
```


## Q02

What is the net GMV (GMV minus refunds) by city since launch? Rank the cities.

**1. Bengaluru ₹3,21,23,771.74 · 2. Mumbai ₹2,91,64,027.49 · 3. Gurugram ₹1,70,17,372.66 · 4. Hyderabad ₹1,68,15,852.52**

```sql
WITH city_sales AS (
    SELECT
        city_standardised AS city,
        SUM(net_gmv) AS net_gmv
    FROM orders
    WHERE is_post_launch
    GROUP BY city_standardised
)

SELECT
    RANK() OVER (ORDER BY net_gmv DESC) AS city_rank,
    city,
    ROUND(net_gmv, 2) AS net_gmv
FROM city_sales
ORDER BY city_rank, city;
```


## Q03

What share of orders since launch are night orders (%)?

**16.89% (29,343 of 173,726)**

```sql
SELECT
    COUNT(*) AS total_orders,
    COUNT(*) FILTER (WHERE is_night) AS night_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE is_night)
        / COUNT(*),
        2
    ) AS night_share_pct
FROM orders
WHERE is_post_launch;
```


## Q04

What is the average order value (GMV) of night orders and of day orders since launch?

**Day ₹575.30 · Night ₹475.08**

```sql
SELECT
    hour_band,
    COUNT(*) AS delivered_orders,
    ROUND(SUM(gmv), 2) AS gross_gmv,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM orders
WHERE is_post_launch
GROUP BY hour_band
ORDER BY hour_band;
```


## Q05

What is the on-time % (delivered within the promised minutes) for night and for day orders since launch?

**Day 66.58% · Night 80.31%**

```sql
SELECT
    hour_band,
    COUNT(*) AS delivered_orders,
    COUNT(*) FILTER (WHERE is_on_time) AS on_time_orders,
    COUNT(*) FILTER (WHERE NOT is_on_time) AS late_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE is_on_time)
        / COUNT(*),
        2
    ) AS on_time_pct
FROM orders
WHERE is_post_launch
GROUP BY hour_band
ORDER BY hour_band;
```


## Q06

What is the contribution margin per order for night and for day orders since launch (net revenue after discounts, minus rider cost, packaging and night store cost, including store-nights with no orders)?

**Day ₹97.17 · Night −₹21.52**

```sql
WITH period_economics AS (

    SELECT
        'Day' AS hour_band,
        COUNT(*) AS orders,
        SUM(net_revenue) AS net_revenue,
        SUM(rider_cost) AS rider_cost,
        SUM(packaging_cost) AS packaging_cost,
        0 AS fixed_store_cost,
        SUM(variable_contribution) AS contribution_margin

    FROM order_economics
    WHERE NOT is_night

    UNION ALL

    SELECT
        'Night' AS hour_band,
        SUM(night_orders) AS orders,
        SUM(net_revenue) AS net_revenue,
        SUM(rider_cost) AS rider_cost,
        SUM(packaging_cost) AS packaging_cost,
        SUM(fixed_store_cost) AS fixed_store_cost,
        SUM(contribution_margin) AS contribution_margin

    FROM store_night_economics
)

SELECT
    hour_band,
    orders,

    ROUND(net_revenue, 2) AS net_revenue,
    ROUND(rider_cost, 2) AS rider_cost,
    ROUND(packaging_cost, 2) AS packaging_cost,
    ROUND(fixed_store_cost, 2) AS fixed_store_cost,
    ROUND(contribution_margin, 2) AS total_cm,

    ROUND(
        contribution_margin / NULLIF(orders, 0), 2
    ) AS cm_per_order

FROM period_economics
ORDER BY hour_band;
```


## Q07

Which city has the most negative contribution margin per night order?

**Hyderabad · −₹52.14 per night order**

```sql
WITH city_economics AS (
    SELECT
        city,

        COUNT(DISTINCT store_id) AS stores,
        COUNT(*) AS store_nights,
        SUM(night_orders) AS night_orders,

        SUM(net_revenue) AS net_revenue,
        SUM(rider_cost) AS rider_cost,
        SUM(packaging_cost) AS packaging_cost,

        SUM(variable_contribution) AS variable_contribution,
        SUM(fixed_store_cost) AS fixed_store_cost,
        SUM(contribution_margin) AS total_cm

    FROM store_night_economics
    GROUP BY city
),

city_margins AS (
    SELECT
        *,
        total_cm / NULLIF(night_orders, 0) AS cm_per_order
    FROM city_economics
)

SELECT
    RANK() OVER (
        ORDER BY cm_per_order ASC
    ) AS loss_rank,

    city,
    stores,
    store_nights,
    night_orders,

    ROUND(net_revenue, 2) AS net_revenue,
    ROUND(rider_cost, 2) AS rider_cost,
    ROUND(packaging_cost, 2) AS packaging_cost,
    ROUND(variable_contribution, 2) AS variable_contribution,
    ROUND(fixed_store_cost, 2) AS fixed_store_cost,
    ROUND(total_cm, 2) AS total_cm,
    ROUND(cm_per_order, 2) AS cm_per_order

FROM city_margins
ORDER BY loss_rank, city;
```


## Q08

What is the night repeat rate: of customers with at least one night order since launch, what % placed 2 or more?

**85.72% (7,687 of 8,968)**

```sql
WITH night_customers AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM orders
    WHERE is_post_launch
        AND is_night
    GROUP BY customer_id
)

SELECT
    COUNT(*) AS total_night_customers,

    COUNT(*) FILTER (
        WHERE night_orders = 1
    ) AS single_order_customers,

    COUNT(*) FILTER (
        WHERE night_orders >= 2
    ) AS repeat_customers,

    ROUND(
        100.0 * COUNT(*) FILTER (WHERE night_orders >= 2)
        / NULLIF(COUNT(*), 0),
        2
    ) AS night_repeat_rate_pct

FROM night_customers;
```


## Q09

What is the refund rate (refunded GMV as % of GMV) for night and for day orders since launch?

**Day 1.81% · Night 2.72%**

```sql
SELECT
    hour_band,
    COUNT(*) AS delivered_orders,
    COUNT(*) FILTER (WHERE is_refunded) AS refunded_orders,
    ROUND(SUM(gmv), 2) AS gross_gmv,
    ROUND(SUM(refund_amount), 2) AS refunded_gmv,
    ROUND(
        100.0 * SUM(refund_amount)
        / NULLIF(SUM(gmv), 0),
        2
    ) AS refund_rate_pct
FROM orders
WHERE is_post_launch
GROUP BY hour_band
ORDER BY hour_band;
```


## Q10

How many duplicate order rows did you remove?

**3,702 excess rows**

```sql
SELECT
    COUNT(*) AS raw_rows,
    COUNT(DISTINCT order_id) AS unique_transactions,
    COUNT(*) - COUNT(DISTINCT order_id) AS duplicates_removed
FROM orders_raw;
```


## Q11

How many raw rows have timestamps stamped in UTC?

**102,224 UTC rows**

```sql
SELECT
    COUNT(*) AS utc_timestamp_rows
FROM orders_raw
WHERE created_at LIKE '%Z';
```


## Q12

Experiment: how many night orders per assigned user did the free-delivery group and the control group place since launch, and what is the % lift?

**Free delivery 0.746706 · Control 0.650129 · Lift +14.85%**

```sql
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
```
