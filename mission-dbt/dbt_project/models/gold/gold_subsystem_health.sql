{{ config(materialized='table') }}

-- 🥇 Gold: the Flight Director's first question — "which subsystem is unhappy?"
SELECT
    subsystem_code,
    subsystem_name,
    criticality,
    COUNT(*)                                                        AS event_count,
    SUM(CASE WHEN is_anomaly THEN 1 ELSE 0 END)                     AS anomaly_count,
    ROUND(100.0 * SUM(CASE WHEN is_anomaly THEN 1 ELSE 0 END)
          / COUNT(*), 2)                                            AS anomaly_rate_pct,
    ROUND(AVG(reading), 3)                                          AS avg_reading
FROM {{ ref('silver_events') }}
GROUP BY 1, 2, 3
ORDER BY anomaly_count DESC
