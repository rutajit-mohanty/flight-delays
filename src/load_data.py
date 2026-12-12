"""
Combines the 12 monthly BTS flight files for 2025 into a single Parquet file.

Keeps 21 of the ~110 columns.

The output Parquet file is smaller and faster to query than the raw CSV files (data/raw 2.95 GB → data/interim 89 MB).

Input:  data/raw/flights_2025_*.csv (_01 to _12)
        (BTS Reporting Carrier On-Time Performance, downloaded from TranStats)
Output: data/interim/flights_2025.parquet

Run from the project folder: python src/load_data.py
"""

import duckdb
from pathlib import Path

# data/interim isn't on GitHub (placed in .gitignore) so create it if it doesn't exist.
Path("data/interim").mkdir(parents=True, exist_ok=True)

# Keep only the columns the analysis needs (21 of 110). To use another column later, add it here and re-run.
duckdb.sql("""
    COPY (
        SELECT FlightDate, Reporting_Airline,
            Flight_Number_Reporting_Airline,
            Tail_Number,                                    -- which aircraft: required to follow planes through the day
            Origin, Dest, 
            CRSDepTime, CRSArrTime, 
            DepTime, ArrTime, 
            DepDelay, ArrDelay, DepDel15, ArrDel15, 
            Cancelled, Diverted, 
            CarrierDelay, WeatherDelay, NASDelay, SecurityDelay,
            LateAircraftDelay                               -- what to check propagation results against
        FROM read_csv('data/raw/flights_2025_*.csv', union_by_name = true)
    ) TO 'data/interim/flights_2025.parquet' (FORMAT parquet)
""")

print("Saved data/interim/flights_2025.parquet")

# Verify the number of rows in the Parquet file matches the number of rows in the CSV files.
# Expected: 7,001,619, the same total first_look.py counted from the raw CSVs
print(duckdb.sql("""
        SELECT COUNT(*) AS total_rows
        FROM read_parquet('data/interim/flights_2025.parquet')
"""))