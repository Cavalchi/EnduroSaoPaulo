-- ============================================
-- fct_stints: Groups consecutive laps into stints
-- A new stint starts after every pit exit lap
-- This is the CORE model for race strategy analysis
-- ============================================

with laps_with_stint as (
    select
        car_number,
        lap_number,
        driver_name,
        lap_time_s,
        s1_s,
        s2_s,
        s3_s,
        flag,
        is_clean_lap,
        is_pit_in,
        is_pit_out,
        pit_time_s,
        team,
        class,

        -- Stint number: increments on every pit-out lap
        sum(case when is_pit_out then 1 else 0 end) over (
            partition by car_number
            order by lap_number
            rows between unbounded preceding and current row
        ) + 1 as stint_number

    from {{ ref('stg_laps') }}
),

-- Rank clean laps within each stint for degradation calc
clean_laps_ranked as (
    select
        car_number,
        stint_number,
        lap_time_s,
        row_number() over (partition by car_number, stint_number order by lap_number asc) as clean_lap_asc,
        row_number() over (partition by car_number, stint_number order by lap_number desc) as clean_lap_desc
    from laps_with_stint
    where is_clean_lap = true
),

-- First 3 and last 3 clean laps avg for degradation
degradation as (
    select
        car_number,
        stint_number,
        round(avg(case when clean_lap_asc <= 3 then lap_time_s end)::numeric, 3) as avg_first_3_s,
        round(avg(case when clean_lap_desc <= 3 then lap_time_s end)::numeric, 3) as avg_last_3_s
    from clean_laps_ranked
    group by car_number, stint_number
),

stint_stats as (
    select
        l.car_number,
        l.stint_number,
        min(l.driver_name) as driver,
        min(l.team) as team,
        min(l.class) as class,

        -- Lap range
        min(l.lap_number) as stint_start_lap,
        max(l.lap_number) as stint_end_lap,
        count(*) as total_laps,
        count(*) filter (where l.is_clean_lap) as clean_laps,

        -- Pace (clean laps only)
        round(avg(l.lap_time_s) filter (where l.is_clean_lap)::numeric, 3) as avg_pace_s,
        round(min(l.lap_time_s) filter (where l.is_clean_lap)::numeric, 3) as best_lap_s,
        round(max(l.lap_time_s) filter (where l.is_clean_lap)::numeric, 3) as worst_lap_s,

        -- FCY laps in this stint
        count(*) filter (where l.flag = 'FCY') as fcy_laps,

        -- Pit time at end of stint (if any)
        max(l.pit_time_s) filter (where l.is_pit_out) as pit_exit_time_s

    from laps_with_stint l
    group by l.car_number, l.stint_number
)

select
    s.*,
    d.avg_first_3_s,
    d.avg_last_3_s,
    round((d.avg_last_3_s - d.avg_first_3_s)::numeric, 3) as degradation_s
from stint_stats s
left join degradation d on s.car_number = d.car_number and s.stint_number = d.stint_number
order by s.car_number, s.stint_number
