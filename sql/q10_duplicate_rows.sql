SELECT
    COUNT(*) AS raw_rows,
    COUNT(DISTINCT order_id) AS unique_transactions,
    COUNT(*) - COUNT(DISTINCT order_id) AS duplicates_removed
FROM orders_raw;
