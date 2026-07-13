-- ============================================
-- fct_gap_evolution: Lap-by-lap cumulative time and gap
-- Shows the gap between any car and the race leader
-- Key model for the Alpine case study visualization
-- ============================================

with cumulative as (
    select
        car_number,
        lap_number,
        driver_name,
        lap_time_s,
        flag,
        is_clean_lap,
        is_pit_in,
        is_pit_out,
        team,
        class,

        -- Cumulative race time for this car
        sum(lap_time_s) over (
            partition by car_number
            order by lap_number
        ) as cumulative_s

    from {{ ref('stg_laps') }}
),

-- Get the leader's cumulative time at each lap
leader_time as (
    select
        lap_number,
        min(cumulative_s) as leader_cumulative_s
    from cumulative
    group by lap_number
)

select
    c.car_number,
    c.lap_number,
    c.driver_name,
    c.lap_time_s,
    c.flag,
    c.is_clean_lap,
    c.is_pit_in,
    c.is_pit_out,
    c.team,
    c.class,
    c.cumulative_s,

    -- Gap to overall leader at this lap
    round((c.cumulative_s - l.leader_cumulative_s)::numeric, 3) as gap_to_leader_s,

    -- Gap between Alpine #35 and BMW #15 (for case study)
    round((c.cumulative_s - coalesce(
        (select c2.cumulative_s from cumulative c2
         where c2.car_number = '15' and c2.lap_number = c.lap_number),
        c.cumulative_s
    ))::numeric, 3) as gap_to_bmw15_s

from cumulative c
join leader_time l on c.lap_number = l.lap_number
order by c.car_number, c.lap_number
