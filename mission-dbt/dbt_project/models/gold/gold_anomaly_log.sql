{{
    config(
        materialized='incremental',
        unique_key='event_id',
        incremental_strategy='delete+insert'
    )
}}

-- 🥇 Gold (deep-space annex): an append-only log of every anomaly the relay
-- network sees. Incremental: after the first run, only events newer than the
-- newest row we already hold are processed — the downlink never stops, and
-- neither does this table.
SELECT
    event_id,
    event_ts,
    subsystem_code,
    subsystem_name,
    channel,
    reading,
    unit,
    status_clean,
    operator,
    station
FROM {{ ref('silver_events') }}
WHERE is_anomaly
{% if is_incremental() %}
  AND event_ts > (SELECT MAX(event_ts) FROM {{ this }})
{% endif %}