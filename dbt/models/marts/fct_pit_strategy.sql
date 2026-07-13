-- ============================================
-- fct_pit_strategy: Pit stop strategy comparison
-- Aggregated view of each car's pit strategy
-- ============================================

with pit_data as (
    select * from {{ ref('stg_pit_stops') }}
),

car_info as (
    select * from {{ ref('dim_cars') }}
)

select
    c.car_number,
    c.team,
    c.class,
    c.final_position,

    -- Pit counts
    c.total_pit_stops,
    c.driver_changes,

    -- Timing
    c.total_pit_time_s,
    round(c.total_pit_time_s / nullif(c.total_pit_stops, 0)::numeric, 1) as avg_pit_duration_s,

    -- Best and worst pit
    (select round(min(pit_duration_s)::numeric, 1) from pit_data p where p.car_number = c.car_number) as fastest_pit_s,
    (select round(max(pit_duration_s)::numeric, 1) from pit_data p where p.car_number = c.car_number) as slowest_pit_s,

    -- Delta to P1 pit time
    round((c.total_pit_time_s - (
        select c2.total_pit_time_s from car_info c2 where c2.final_position = 1
    ))::numeric, 1) as pit_time_delta_vs_p1_s,

    -- Total laps
    c.total_laps

from car_info c
where c.class = 'HYPERCAR'
order by c.final_position
