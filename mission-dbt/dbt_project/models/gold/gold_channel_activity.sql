{{ config(materialized='table') }}

-- 🥇 Gold: "which measurements are the noisiest?" — anomaly rate per channel.
SELECT
    channel,
    COUNT(*)                                          AS event_count,
    SUM(CASE WHEN is_anomaly THEN 1 ELSE 0 END)       AS anomaly_count,
    ROUND(100.0 * SUM(CASE WHEN is_anomaly THEN 1 ELSE 0 END)
          / COUNT(*), 2)                              AS anomaly_rate_pct
FROM {{ ref('silver_events') }}
GROUP BY 1
ORDER BY anomaly_count DESC
