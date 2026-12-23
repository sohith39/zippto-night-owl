CREATE OR REPLACE VIEW store_night_calendar AS

WITH operating_dates AS (
    SELECT CAST(calendar_date AS DATE) AS operating_date

    FROM GENERATE_SERIES(
        DATE '2026-09-28',
        DATE '2026-11-22',
        INTERVAL '1 day'
    ) AS dates(calendar_date)
),

eligible_stores AS (
    SELECT
        store_id,
        city
    FROM stores
    WHERE night_enabled
)

SELECT
    s.store_id,
    s.city,
    d.operating_date,
    c.night_store_cost AS fixed_store_cost

FROM eligible_stores AS s

CROSS JOIN operating_dates AS d
CROSS JOIN cost_parameters AS c;
