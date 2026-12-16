{% snapshot relay_station_snapshot %}

{{
    config(
      target_schema='snapshots',
      unique_key='station_code',
      strategy='check',
      check_cols=['status', 'range_km']
    )
}}

-- 📸 Snapshot: remember how the relay network used to look.
-- A table is overwritten on every run; a snapshot keeps the history —
-- what a value was, and when it changed.
SELECT
    station_code,
    station_name,
    station_class,
    range_km,
    status
FROM {{ ref('relay_stations') }}

{% endsnapshot %}