-- ============================================
-- dim_cars: Car dimension with team, class, drivers
-- ============================================

with car_info as (
    select
        car_number,
        min(team) as team,
        min(class) as class,
        min(manufacturer) as manufacturer,
        count(distinct driver_name) as num_drivers,
        string_agg(distinct driver_name, ', ' order by driver_name) as drivers
    from {{ ref('stg_laps') }}
    group by car_number
),

final_position as (
    select
        car_number,
        position as final_position,
        laps as total_laps,
        gap_first
    from {{ ref('stg_classification') }}
    where hour = 6
),

pit_summary as (
    select
        car_number,
        count(*) as total_pit_stops,
        round(sum(pit_duration_s)::numeric, 1) as total_pit_time_s,
        count(*) filter (where is_driver_change) as driver_changes
    from {{ ref('stg_pit_stops') }}
    group by car_number
)

select
    c.car_number,
    c.team,
    c.class,
    c.manufacturer,
    c.num_drivers,
    c.drivers,
    f.final_position,
    f.total_laps,
    f.gap_first,
    coalesce(p.total_pit_stops, 0) as total_pit_stops,
    coalesce(p.total_pit_time_s, 0) as total_pit_time_s,
    coalesce(p.driver_changes, 0) as driver_changes
from car_info c
left join final_position f on c.car_number = f.car_number
left join pit_summary p on c.car_number = p.car_number
order by f.final_position
