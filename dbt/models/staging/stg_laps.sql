-- ============================================
-- stg_laps: Clean, typed lap-by-lap timing data
-- Filters: removes outlier laps (Toyota #8 pit stop = 18min)
-- ============================================

with source as (
    select * from {{ source('raw', 'laps') }}
),

cleaned as (
    select
        car_number,
        lap_number,
        driver_name,

        -- Timing
        lap_time_s,
        s1_seconds     as s1_s,
        s2_seconds     as s2_s,
        s3_seconds     as s3_s,
        elapsed_s,
        kph,
        top_speed      as top_speed_kph,

        -- Pit info
        pit_entry,
        pit_time_s,

        -- Context
        flag_at_fl     as flag,
        class,
        team,
        manufacturer,

        -- Derived: is this a "clean" racing lap?
        case
            when pit_entry = true then false               -- entering pit = inflated S3
            when pit_time_s is not null
                 and pit_time_s > 30 then false            -- exiting pit = inflated S1
            when flag_at_fl = 'FCY' then false             -- under full course yellow
            when lap_number = 1 then false                 -- formation/start lap
            when lap_time_s > 150 then false               -- extreme outlier (SC restart, etc.)
            else true
        end as is_clean_lap,

        -- Derived: is this a pit-in lap?
        pit_entry as is_pit_in,

        -- Derived: is this a pit-out lap?
        case
            when pit_time_s is not null
                 and pit_time_s > 30 then true
            else false
        end as is_pit_out

    from source
    where lap_time_s is not null
)

select * from cleaned
