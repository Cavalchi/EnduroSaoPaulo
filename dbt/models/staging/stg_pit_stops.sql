-- ============================================
-- stg_pit_stops: Normalized pit stop records
-- Source: Analysis CSV, one row per PIT_TIME lap (raw.pit_stops)
-- ============================================

with source as (
    select * from {{ source('raw', 'pit_stops') }}
),

cleaned as (
    select
        car_number,
        stop_number,
        driver_in,
        driver_out,
        pit_duration_s,
        cumulative_s,
        time_in_raw,
        time_out_raw,

        -- Derived: was there a driver change?
        case
            when driver_in != driver_out then true
            else false
        end as is_driver_change

    from source
    where pit_duration_s is not null
)

select * from cleaned
