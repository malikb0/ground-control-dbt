{{ config(materialized='table') }}

-- 🥇 Gold (deep-space annex): the partner console reads degrees Fahrenheit.
-- The conversion lives in ONE macro — change the rule once, every report follows.
SELECT
    subsystem_code,
    subsystem_name,
    channel,
    COUNT(*)                                                AS event_count,
    ROUND(AVG(reading), 2)                                  AS avg_reading_c,
    ROUND(AVG({{ celsius_to_fahrenheit('reading') }}), 2)  AS avg_reading_f
FROM {{ ref('silver_events') }}
WHERE unit = 'degC'
  AND reading IS NOT NULL
GROUP BY 1, 2, 3
ORDER BY 1, 3