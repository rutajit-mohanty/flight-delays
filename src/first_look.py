import duckdb

print(duckdb.sql("""
    SELECT COUNT(*) AS flights
    FROM read_csv('data/raw/flights_2025_*.csv', union_by_name=true)
"""))