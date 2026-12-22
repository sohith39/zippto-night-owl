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
