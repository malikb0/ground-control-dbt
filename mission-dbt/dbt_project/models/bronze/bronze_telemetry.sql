-- 🥉 Bronze: the downlink exactly as received — no opinions, no cleaning.
SELECT
    event_id,
    event_ts,
    subsystem_raw,
    channel,
    reading,
    unit,
    status_raw,
    operator,
    station,
    note
FROM {{ source('downlink', 'telemetry_raw') }}
