{{ config(materialized='table') }}

-- 🥇 Gold: who is watching the console? Events handled per operator.
SELECT
    COALESCE(NULLIF(operator, ''), 'UNASSIGNED')      AS operator,
    COUNT(*)                                          AS event_count,
    SUM(CASE WHEN is_anomaly THEN 1 ELSE 0 END)       AS anomaly_count
FROM {{ ref('silver_events') }}
GROUP BY 1
ORDER BY event_count DESC
