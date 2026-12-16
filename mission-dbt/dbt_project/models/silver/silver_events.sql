-- 🥈 Silver: the mission's single source of truth for telemetry.
-- Clean, typed, joined to subsystem metadata, with one clear anomaly flag.
SELECT
    e.event_id,
    e.event_ts,
    e.subsystem_code,
    r.subsystem_name,
    r.criticality,
    e.channel,
    e.reading,
    e.unit,
    e.status_clean,
    e.severity_code,
    e.is_out_of_range,
    (COALESCE(e.is_out_of_range, FALSE) OR COALESCE(e.severity_code, 0) >= 1) AS is_anomaly,
    e.operator,
    e.station,
    e.note
FROM {{ ref('silver_telemetry_clean') }} AS e
LEFT JOIN {{ ref('bronze_subsystems') }} AS r
    ON e.subsystem_code = r.subsystem_code
