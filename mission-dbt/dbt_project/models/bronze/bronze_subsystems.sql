-- 🥉 Bronze: the canonical subsystem list (already tidy, so we just copy it).
SELECT
    subsystem_code,
    subsystem_name,
    criticality
FROM {{ source('downlink', 'subsystem_reference') }}
