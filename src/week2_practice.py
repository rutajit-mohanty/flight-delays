import duckdb

# 1. How many flights in 2025 were early, on time, late, or very late on arrival?
print(duckdb.sql("""
    SELECT
        CASE
            WHEN ArrDelay < 0 THEN 'early'
            WHEN ArrDelay < 15 THEN 'on time'
            WHEN ArrDelay < 60 THEN 'late'
            ELSE 'very late'
        END AS arrival_status,
        COUNT(*) AS number_of_flights
    FROM read_parquet('data/interim/flights_2025.parquet')
    WHERE Cancelled = 0 AND Diverted = 0
    GROUP BY arrival_status
    ORDER BY number_of_flights DESC
"""))

# Arrival status of 2025 flights (excluding cancelled and diverted flights, 6,879,485 flights):
# - Early (before schedule): 60.7%
# - On time (0-14 minutes late): 17.0%
# - Late (15-59 minutes late): 14.1%
# - Very late (60+ minutes late): 8.2%
# - About 22% of flights arrived 15+ minutes late, and about 1 in 12 arrived an hour or more late.

# Why are most flights early?
# - This could be due to schedule padding: airlines often publish longer flight times than planes usually need.
#   On a normal day flights arrive early, and the extra time absorbs small delays.
# - Padding works like a buffer in the air, similar to the turnaround buffer on the ground.

# Note to self: cancelled and diverted flights have a NULL ArrDelay. Any comparison with NULL is not true,
# so without the WHERE line they would all fall into ELSE and be labelled 'very late'.

# Caution: 2025 only. Percentages calculated by hand from the counts above.