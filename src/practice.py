import duckdb

# 1. Checking the number of American Airlines flights in the first month of 2025
print(duckdb.sql("""
    SELECT COUNT(*) AS number_of_AA_flights
    FROM read_csv('data/raw/flights_2025_01.csv')
    WHERE Reporting_Airline = 'AA';
"""))

# 75,088 AA flights in the first month of 2025 (including cancelled flights)

# 2. Checking the 10 flights with the longest arrival delays in the first month of 2025
# Showing Date, Airline, Origin, Destination, and Delay
print(duckdb.sql("""
    SELECT FlightDate, Reporting_Airline, Origin, Dest, DepDelay, ArrDelay
    FROM read_csv('data/raw/flights_2025_01.csv')
    ORDER BY ArrDelay DESC
    LIMIT 10;
"""))

# Results:
# - The top 10 arrival delays ranged from 1,843 to 3,282 minutes (about 30.7 to 54.7 hours)
# - All 10 were American Airlines (AA) or its regional airline Envoy (MQ)
# - Most were flying into CLT and DFW, American's main hubs
# - Departure delay was almost the same as arrival delay on every flight,
#   so the delay happened before take-off, not in the air
#   Takeaway: these are extreme outliers, so averages would be misleading;
#   use rates or medians when comparing airlines or airports

# 3a. Checking the flights that left JFK and arrived more than 60 minutes late in the first month of 2025
print(duckdb.sql("""
    SELECT COUNT(*) AS jfk_flights_with_arrival_delay_over_60
    FROM read_csv('data/raw/flights_2025_01.csv')
    WHERE Origin = 'JFK' AND ArrDelay > 60;
"""))

# 579 flights that left JFK and arrived more than 60 minutes late in the first month of 2025

# 3b. Checking the total number of flights that left JFK in January 2025
print(duckdb.sql("""
    SELECT COUNT(*) AS jfk_flights
    FROM read_csv('data/raw/flights_2025_01.csv')
    WHERE Origin = 'JFK' AND Cancelled = 0 AND Diverted = 0
"""))

# 8,164 flights that left JFK in January 2025 (of the flights that were not cancelled or diverted)

# 579 ÷ 8,164 ≈ 0.0709 ≈ 7.09% of flights that left JFK in January 2025 arrived more than 60 minutes late