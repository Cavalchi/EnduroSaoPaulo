-- ============================================
-- stg_classification: Hourly classification snapshots
-- ============================================

with source as (
    select * from {{ source('raw', 'classification') }}
),

cleaned as (
    select
        hour,
        position,
        car_number,
        team,
        class,
        laps,
        total_time_raw,
        gap_first,
        gap_previous,
        status,
        fl_time_raw,

        -- Extract numeric gap (seconds) when possible
        case
            when gap_first = '' or gap_first is null then 0.0
            when gap_first ~ '^\d+\.\d+$' then gap_first::numeric
            else null  -- "1 Laps", "1'17.818" etc. — handled in marts
        end as gap_first_s

    from source
)

select * from cleaned
