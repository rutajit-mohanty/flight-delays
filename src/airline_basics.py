import duckdb

# 1. How many flights did each airline operate in January 2025?
print(duckdb.sql("""
    SELECT Reporting_Airline, COUNT(*) AS number_of_flights
    FROM read_csv('data/raw/flights_2025_01.csv')
    WHERE Cancelled = 0
    GROUP BY Reporting_Airline
    ORDER BY number_of_flights DESC;
"""))

# - The top and bottom airlines by number of flights in January 2025 were:
# - Top: WN (Southwest Airlines) - 102,291 flights
# - Bottom: HA (Hawaiian Airlines) - 6,562 flights

# - The major airlines' networks are bigger than these numbers show, because regional airlines fly some of their flights
#   for them. For example, American's full network is AA plus MQ, OH and parts of OO and YX.

# - Cancellation rate of AA: 75,088 flights were scheduled in January 2025,
#   but only 72,286 operated (excluding cancelled flights).
# - 75,088 - 72,286 = 2,802 cancelled → 2,802 ÷ 75,088 ≈ 3.73% of AA's schedule


# 1b. What share of each airline's scheduled flights were cancelled in January 2025?
print(duckdb.sql("""
    SELECT Reporting_Airline, COUNT(*) AS number_of_flights,
        SUM(Cancelled) AS number_of_cancelled_flights,
        ROUND(SUM(Cancelled) * 100.0 / COUNT(*), 2) AS cancellation_rate_pct
    FROM read_csv('data/raw/flights_2025_01.csv')
    GROUP BY Reporting_Airline
    ORDER BY cancellation_rate_pct DESC;
"""))

# - Check: 1b shows AA with 2,802 cancelled flights (3.73%), matching my manual calculation above

# - The top and bottom airlines by cancellation rate in January 2025 were:
# - Top: OH (PSA Airlines) - 9.0% of flights cancelled
# - Bottom: G4 (Allegiant Airlines) - 1.27% of flights cancelled

# Analysis:
# - PSA's cancellation rate was about 7.1 times Allegiant's (9.0% vs 1.27%)
# - PSA is one of American's regional airlines. When bad weather or congestion hits a hub,
#   majors tend to cancel regional flights first, because cancelling a mainline flight would strand more passengers
#   and cause more disruption to the airline's network.
# - PSA's main hub is Charlotte (CLT), which also appeared in the top-10 longest delays (question 2 in practice.py)
# - Allegiant flies mostly leisure routes from smaller, less congested airports, which may explain its low rate
# - PSA's rate (9.0%) was well above American's own mainline rate (AA: 3.73%), consistent with regional flights being
#   cancelled first
# - Caution: one month only (January = winter storms); this may not hold across all 12 months


# 2. What share of each airline's flights arrived 15+ minutes late?
#    (excluding cancelled and diverted flights, worst to best)

print(duckdb.sql("""
    SELECT Reporting_Airline, COUNT(*) AS number_of_flights,
        ROUND(AVG(DepDel15) * 100.0, 2) AS late_departure_pct,
        ROUND(AVG(ArrDel15) * 100.0, 2) AS late_arrival_pct
    FROM read_csv('data/raw/flights_2025_01.csv')
    WHERE Cancelled = 0 AND Diverted = 0
    GROUP BY Reporting_Airline
    ORDER BY late_arrival_pct DESC
"""))

# Top and bottom airlines by share of flights arriving 15+ minutes late (January 2025):
# - Top: F9 (Frontier Airlines) - 25.98% of flights arrived 15+ minutes late
# - Bottom: HA (Hawaiian Airlines) - 13.55% of flights arrived 15+ minutes late
# - Notable: WN (Southwest Airlines) had the most flights (102,120) but a low late arrival rate (15.21%).
#   Being large doesn't necessarily mean being late, and being small doesn't necessarily mean being on time.

# Departure vs arrival:
# - For 11 of the 14 airlines, the late arrival rate was higher than the late departure rate.
#   Most gaps were small (e.g. AA 18.73% -> 19.23%), but some were larger (MQ 15.74% -> 18.43%, YX 12.22% -> 16.02%).
# - The exceptions were DL, NK and WN. WN was the only notable one (17.45% -> 15.21%).
# - This might be due to how 'departed' is defined. A flight counts as departed when it leaves the gate,
#   not when it takes off, so delays on the ground after pushback add to arrival delay but not departure delay:
#   - De-icing, common in January, happens after leaving the gate and can delay take-off.
#   - Taxi queues can be long at busy airports.
#   - Due to weather and traffic, ATC could hold flights in the air,
#     causing arrival delays even if departure was on time.

# Comparison with 1b:
# - OH (PSA) was worst for cancellations and second-worst for late arrivals. It had a difficult January overall.
# - G4 (Allegiant) had the lowest cancellation rate (1.27%) but the highest late departure rate (23.58%).
#   This may be due to Allegiant's smaller, less congested airports, which may have fewer cancellations
#   but more delays due to limited resources or staffing.
#   It could also point to a different operational strategy, where Allegiant prioritizes operating every flight
#   over being on time. Many Allegiant routes only fly a few times a week, so a cancellation could leave
#   passengers waiting days for the next flight, while a delay only costs them hours.

# Caution: January only. Winter weather likely raises delays, so these results may not hold for other months.


# 3. Which 10 airports had the most departures in January 2025

print(duckdb.sql("""
    SELECT Origin, COUNT(*) AS number_of_departures
    FROM read_csv('data/raw/flights_2025_01.csv')
    WHERE Cancelled = 0
    GROUP BY Origin
    ORDER BY number_of_departures DESC
    LIMIT 10;
"""))

# Top airports by number of departures (January 2025):
# - 1. DEN (Denver) - 24,419 departures
#   This makes sense. Denver is a hub for three airlines: United, Southwest and Frontier.
# - 2. DFW (Dallas/Fort Worth) - 23,532 departures
#   American Airlines' largest hub.
# - 3. ATL (Atlanta) - 22,633 departures
#   This is a surprise, as Atlanta is often called the world's busiest airport. However, this counts flights,
#   not passengers. Delta may fly more large planes at ATL, carrying more passengers per flight.
#   Also, this data only contains airlines that report to BTS. Endeavor (9E) is Delta's main regional airline.
#   It isn't in the list from Q2 and flies many ATL flights, so ATL is likely undercounted.
# - Most of the top 10 are airline hubs (DEN, DFW, ATL, ORD, CLT, PHX, SEA). LAS and MCO are mainly
#   leisure airports, busy because people travel there rather than connect through them.

# Caution: January only. Rankings may differ in other months, e.g. leisure airports in summer.