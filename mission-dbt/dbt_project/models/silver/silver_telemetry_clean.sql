{{ config(materialized='ephemeral') }}

-- 🥈 Silver (intermediate): translate the raw downlink into typed, canonical values.
--   * collapse subsystem aliases   (ENG / eng / Engine / E-01  ->  ENG)
--   * map status spellings          (ok / NOM / green          ->  NOMINAL)
--   * normalise units               (C / pct / kbit/s          ->  degC / % / kbps)
--   * keep only known subsystems, and one row per event id
WITH normalised AS (
    SELECT
        t.event_id,
        CAST(t.event_ts AS TIMESTAMP)             AS event_ts,
        a.subsystem_code,
        t.channel,
        CAST(t.reading AS DOUBLE)                 AS reading,
        COALESCE(u.unit_canonical, t.unit)        AS unit,
        COALESCE(s.status_clean, 'UNKNOWN')       AS status_clean,
        s.severity                                AS severity_code,
        t.operator,
        t.station,
        t.note,
        spec.nominal_min,
        spec.nominal_max,
        CASE
            WHEN t.reading IS NULL THEN NULL
            WHEN CAST(t.reading AS DOUBLE) < spec.nominal_min
              OR CAST(t.reading AS DOUBLE) > spec.nominal_max THEN TRUE
            ELSE FALSE
        END                                       AS is_out_of_range,
        ROW_NUMBER() OVER (
            PARTITION BY t.event_id
            ORDER BY CAST(t.event_ts AS TIMESTAMP) DESC
        )                                         AS _rn
    FROM {{ ref('bronze_telemetry') }} AS t
    -- inner join: we only process telemetry from subsystems we recognise
    JOIN {{ ref('subsystem_aliases') }} AS a
        ON t.subsystem_raw = a.alias
    LEFT JOIN {{ ref('status_map') }} AS s
        ON t.status_raw = s.status_raw
    LEFT JOIN {{ ref('unit_map') }} AS u
        ON t.unit = u.unit_raw
    LEFT JOIN {{ ref('channel_specs') }} AS spec
        ON a.subsystem_code = spec.subsystem_code
       AND t.channel = spec.channel
)

SELECT * EXCLUDE (_rn)
FROM normalised
WHERE _rn = 1
