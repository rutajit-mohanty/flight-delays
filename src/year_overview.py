import duckdb

# 1. How many flights operated in each month of 2025?
print(duckdb.sql("""
    SELECT month(FlightDate) AS month, COUNT(*) AS number_of_flights,
        ROUND(COUNT(*) * 1.0 / COUNT(DISTINCT FlightDate), 0) AS flights_per_day
    FROM read_parquet('data/interim/flights_2025.parquet')
    WHERE Cancelled = 0
    GROUP BY month
    ORDER BY month;
"""))

# Quietest and busiest months by flights per day (2025, operated flights only):
# - Quietest: Jan - 16,885 flights per day
# - Busiest: Jun - 20,061 flights per day
# - ~19% more flights per day in June compared to January.

# Totals vs flights per day: 
# - Going by totals, February looks quietest (497,479) and July busiest (615,955).
# - However, this is affected by the number of days in each month: February has 28 days, July has 31.
# - By flights per day, February (17,767) is actually busier than January, while June is busier than July (19,870).

# Seasonal pattern:
# - Low in winter (Jan-Feb), high from spring to summer (Mar-Aug), a dip in September, a rise in October, 
#   then lower again in November-December.
# - January could be low due to post-holiday lull as well as winter storms.
# - This only counts operated flights, so January's low figure may partly reflect winter cancellations.
# - Summer could be high due to peak vacation travel, while October may be high due to fall break, plus business
#   travel and conferences picking up after summer.

# Caution: one year only (2025). Seasonal patterns may shift from year to year.


# 2. Which major airports have the worst and best on-time departure rates?

# 2a. Worst on-time departure rates (2025, operated flights only, airports with at least 50,000 flights):
print(duckdb.sql("""
    SELECT Origin, COUNT(*) AS number_of_flights, 
        ROUND(AVG(DepDel15) * 100.0, 2) AS late_departure_pct
    FROM read_parquet('data/interim/flights_2025.parquet')
    WHERE Cancelled = 0 AND Diverted = 0
    GROUP BY Origin
    HAVING COUNT(*) >= 50000
    ORDER BY late_departure_pct DESC
    LIMIT 10;
"""))

# 2b. Best on-time departure rates (2025, operated flights only, airports with at least 50,000 flights):
print(duckdb.sql("""
    SELECT Origin, COUNT(*) AS number_of_flights, 
        ROUND(AVG(DepDel15) * 100.0, 2) AS late_departure_pct
    FROM read_parquet('data/interim/flights_2025.parquet')
    WHERE Cancelled = 0 AND Diverted = 0
    GROUP BY Origin
    HAVING COUNT(*) >= 50000
    ORDER BY late_departure_pct ASC
    LIMIT 10;
"""))

# Worst and best airports by share of late departures (2025, excluding cancelled and diverted flights,
# airports with at least 50,000 flights):
# - Worst: DFW (Dallas-Fort Worth) - 28.56% of departures were 15+ minutes late
# - Best: HNL (Honolulu) - 12.75% of departures were 15+ minutes late,
#   matching Hawaiian being the most punctual airline in January

# Dallas:
# - Dallas has both airports in the top 2: DFW (American's largest hub)
#   and DAL (Love Field, a Southwest airport).
# - Since the two airports are run mainly by different airlines, this points to a regional cause,
#   such as Texas thunderstorms or shared airspace, rather than one specific airport or airline.

# Weather patterns:
# - Three Florida airports are in the worst 10 (MIA, FLL, MCO). Florida has frequent summer
#   thunderstorms, which may explain this.
# - Five West Coast and mountain airports are in the best 10 (SLC, PDX, SMF, LAX, SFO).
#   The milder weather there may help.

# Airlines:
# - Three Delta hubs are in the best 10 (SLC, MSP, DTW). This may reflect Delta's operational
#   reliability, though Delta's main hub, ATL, appears in neither list.

# Washington, DC:
# - DCA is among the worst 10 (25.50%), while IAD is among the best 10 (17.78%).
# - Both airports serve the same city and share the same weather.
# - This suggests a cause specific to the airport: DCA is small and congested,
#   while IAD is larger and has more space.

# Caution: 2025 only. These are possible explanations, not proven causes.