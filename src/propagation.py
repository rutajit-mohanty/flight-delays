import duckdb

# P(next departure late | previous arrival late) vs P(next departure late | previous arrival on time), 2025
print(duckdb.sql("""
    WITH flights_minutes AS (
        SELECT Tail_Number, FlightDate, Origin, Dest, DepDelay, DepDel15, ArrDel15,
            CAST(CRSDepTime AS INTEGER) // 100 * 60 + CAST(CRSDepTime AS INTEGER) % 100 AS dep_minutes
        FROM read_parquet('data/interim/flights_2025.parquet')
        WHERE Cancelled = 0 AND Diverted = 0 AND Tail_Number IS NOT NULL
    ),
    flights_timed AS (
        SELECT *,
            FlightDate + to_minutes(dep_minutes) + to_minutes(CAST(DepDelay AS INTEGER)) AS actual_dep
        FROM flights_minutes
    ),
    with_prev AS (
        SELECT *,
            LAG(Dest) OVER (PARTITION BY Tail_Number ORDER BY actual_dep) AS prev_dest,
            LAG(ArrDel15) OVER (PARTITION BY Tail_Number ORDER BY actual_dep) AS prev_arr_late
        FROM flights_timed
    )
    SELECT
        COUNT(*) AS connected_flights,
        ROUND(AVG(DepDel15) * 100.0, 1) AS late_departure_pct_overall,
        ROUND(AVG(CASE WHEN prev_arr_late = 1 THEN DepDel15 END) * 100.0, 1) AS late_departure_pct_after_late_arrival,
        ROUND(AVG(CASE WHEN prev_arr_late = 0 THEN DepDel15 END) * 100.0, 1) AS late_departure_pct_after_on_time_arrival
    FROM with_prev
    WHERE prev_dest = Origin
"""))

# - Delay propagation along each aircraft's sequence of flights (2025, excluding cancelled and diverted flights):
# - Connected flights: 6,768,802 (flights where the plane flew in on its previous flight, prev_dest = Origin)
# - Late departure (15+ min), all connected flights: 21.4%
# - Late departure after a late arrival:              54.3%
# - Late departure after an on-time arrival:          12.0%

# - Findings:
# - A plane that arrives late is about 4.5 times as likely to leave late on its next flight (54.3% / 12.0%).
# - But in 45.7% of cases, a late arrival did not lead to a late departure. Something absorbed the delay,
#   which is most likely slack in the turnaround (slack is the ground time beyond what the plane needs).
# - How much slack stops a delay from spreading is the main question of this project.

# Caution: this shows a link, not proof of cause. The same event (e.g. a storm at an airport) can delay
# both a plane's arrival and its next departure, so not all of the 54.3% is delay being passed on.
# Times are local; flights are ordered by actual departure, and prev_dest = Origin drops broken chains.