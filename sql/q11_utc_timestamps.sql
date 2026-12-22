SELECT
    COUNT(*) AS utc_timestamp_rows
FROM orders_raw
WHERE created_at LIKE '%Z';
