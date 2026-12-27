import duckdb

# 1. Which 5 aircraft flew the most flights on 15 January 2025?
print(duckdb.sql("""
    SELECT Tail_Number, COUNT(*) AS number_of_flights
    FROM read_parquet('data/interim/flights_2025.parquet')
    WHERE FlightDate = '2025-01-15' AND Cancelled = 0
    GROUP BY Tail_Number
    ORDER BY number_of_flights DESC
    LIMIT 5
"""))

# 2. Follow aircraft N490HA through its flights on 15 January 2025
print(duckdb.sql("""
    SELECT CRSDepTime, Origin, Dest, DepDelay, ArrDelay,
        LAG(Dest) OVER (PARTITION BY Tail_Number ORDER BY CRSDepTime) AS prev_dest,
        LAG(ArrDelay) OVER (PARTITION BY Tail_Number ORDER BY CRSDepTime) AS prev_arr_delay
    FROM read_parquet('data/interim/flights_2025.parquet')
    WHERE Tail_Number = 'N490HA' AND FlightDate = '2025-01-15' AND Cancelled = 0
    ORDER BY CRSDepTime
"""))

# 3. Which 5 flights on 15 January 2025 had the most delay caused by a late incoming aircraft?
print(duckdb.sql("""
    SELECT Tail_Number, Reporting_Airline, Origin, CRSDepTime, LateAircraftDelay
    FROM read_parquet('data/interim/flights_2025.parquet')
    WHERE FlightDate = '2025-01-15' AND Cancelled = 0
    ORDER BY LateAircraftDelay DESC NULLS LAST
    LIMIT 5
"""))

# 4. Follow aircraft N75854 (United) through its flights on 15 January 2025
print(duckdb.sql("""
    SELECT CRSDepTime, Origin, Dest, DepDelay, ArrDelay,
        LAG(Dest) OVER (PARTITION BY Tail_Number ORDER BY CRSDepTime) AS prev_dest,
        LAG(ArrDelay) OVER (PARTITION BY Tail_Number ORDER BY CRSDepTime) AS prev_arr_delay
    FROM read_parquet('data/interim/flights_2025.parquet')
    WHERE Tail_Number = 'N75854' AND FlightDate = '2025-01-15' AND Cancelled = 0
    ORDER BY CRSDepTime
"""))

# Rotation check failed on rows 4 and 5: prev_dest doesn't match Origin
# (row 4: IAH vs ORD, row 5: ORD vs SFO), so the flights are in the wrong order.

# Cause: 
# - Likely an aircraft swap.
#   The actual order the plane flew was: IAD -> MCO -> IAH -> ORD -> IAH (landed ~22:55) -> SFO (left ~00:13)
# - The 18:35 IAH -> SFO flight was originally meant for a different aircraft.
# - After a disruption, United reassigned it to N75854, so it waited for this plane to arrive from ORD
#   and left 338 minutes late. This matches its LateAircraftDelay of 305 minutes.

# Lesson:
# - By sorting by scheduled time (CRSDepTime), the query breaks during disruptions, which is what this project is studying.
# - It is better to sort by actual departure time instead.
# - Need to watch out for: 
#   - Midnight: The SFO flight left at 00:13 on 16 January but is recorded under 15 January.
#     Use actual departure = scheduled departure + DepDelay minutes
#   - Time zones: Times are local, so the same clock time at two different airports could be hours apart.

# 5. Rebuild N75854's day in actual departure order (15 January 2025)
print(duckdb.sql("""
    SELECT CRSDepTime, DepDelay, Origin, Dest,
        CAST(CRSDepTime AS INTEGER) // 100 * 60 + CAST(CRSDepTime AS INTEGER) % 100 AS dep_minutes,
        FlightDate + to_minutes(CAST(CRSDepTime AS INTEGER) // 100 * 60 + CAST(CRSDepTime AS INTEGER) % 100) AS scheduled_dep, 
        FlightDate + to_minutes(CAST(CRSDepTime AS INTEGER) // 100 * 60 + CAST(CRSDepTime AS INTEGER) % 100) 
            + to_minutes(CAST(DepDelay AS INTEGER)) AS actual_dep
    FROM read_parquet('data/interim/flights_2025.parquet')
    WHERE Tail_Number = 'N75854' AND FlightDate = '2025-01-15' AND Cancelled = 0
    ORDER BY actual_dep
"""))

# - As long as sorted by actual departure (scheduled departure + DepDelay), the flights are put in the order the plane
#   really flew them.
# - The midnight crossing is handled automatically; SFO flight's actual departure becomes 2025-01-16 00:13

# 6. Same day but rebuilt with CTEs
print(duckdb.sql("""
    WITH flights_minutes AS (
        SELECT Tail_Number, FlightDate, CRSDepTime, DepDelay, ArrDelay, Origin, Dest,
            CAST(CRSDepTime AS INTEGER) // 100 * 60 + CAST(CRSDepTime AS INTEGER) % 100 AS dep_minutes
        FROM read_parquet('data/interim/flights_2025.parquet')
        WHERE Tail_Number = 'N75854' AND FlightDate = '2025-01-15' AND Cancelled = 0
    ),
    flights_timed AS (
        SELECT *,
            FlightDate + to_minutes(dep_minutes) + to_minutes(CAST(DepDelay AS INTEGER)) AS actual_dep
        FROM flights_minutes
    )
    SELECT actual_dep, Origin, Dest, DepDelay, ArrDelay,
        LAG(Dest) OVER (PARTITION BY Tail_Number ORDER BY actual_dep) AS prev_dest,
        LAG(ArrDelay) OVER (PARTITION BY Tail_Number ORDER BY actual_dep) AS prev_arr_delay
    FROM flights_timed
    ORDER BY actual_dep
"""))

# - Rotation check passes: prev_dest matches Origin on every row, 
#   so ordering by actual departure fixes the problem from query 4

# - The SFO row shows the difference between this plane's delay and LateAircraftDelay:
# - prev_arr_delay = -15: N75854 arrived from ORD 15 minutes early, so it passed on no delay itself.
# - Yet the flight left 338 minutes late, with 305 minutes recorded as LateAircraftDelay.
# - "Late aircraft" here most likely refers to the aircraft originally scheduled for this flight, not N75854.
# - So propagation measured along each tail number and the airline's LateAircraftDelay can differ,
#   and aircraft swaps are one reason. Worth comparing the two in the main analysis.

# Caution: one aircraft on one day. Times are local, so flights across time zones may need adjusting later.