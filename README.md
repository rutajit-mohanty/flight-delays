# Flight Delays
How delays spread from one flight to the next, and how much turnaround buffer stops them. Work in progress.

## Early findings (January 2025)

*Last updated: 11 December 2026*

First look at 539,747 January flights using SQL (DuckDB). Queries are in `src/airline_basics.py`.

- **Cancellations:** PSA Airlines, an American Eagle regional carrier, cancelled 9.0% of its January flights, more than double American's own 3.73%. Regional flights tend to be cut first during disruption.
- **Late arrivals:** Frontier was the least punctual, with 26% of flights arriving 15+ minutes late. Hawaiian was the most punctual at 14%. Southwest, the largest airline by flights, was second best at 15%, so size doesn't mean lateness.
- **Departure vs arrival:** For 11 of 14 airlines, more flights arrived late than departed late. A likely cause is delays after leaving the gate, such as de-icing, taxi queues and air traffic control holds.
- **Busiest airports:** Denver had the most departures (24,419), ahead of Dallas/Fort Worth and Atlanta. Atlanta is likely undercounted, because Delta's main regional airline, Endeavor, isn't in this dataset.

*January only. Winter weather likely raises delays, so these may not hold for the full year.*

## How to run

1. Install the packages: 
   ```
   python -m pip install -r requirements.txt
   ```

2. Download the 2025 data from [BTS TranStats](https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr): Reporting Carrier On-Time Performance, all 12 months, using the "Prezipped File" option.

3. Create a `data/raw/` folder, unzip each month into it, and rename the files by month: `flights_2025_01.csv` (January) to `flights_2025_12.csv` (December).

4. Build the combined data file:
   ```
   python src/load_data.py
   ```
   This creates `data/interim/flights_2025.parquet` (89 MB) and checks that all 7,001,619 rows are present.

## Files

- [`src/load_data.py`](src/load_data.py): combines the 12 monthly CSVs (2.95 GB) into one Parquet file (89 MB)
- [`src/first_look.py`](src/first_look.py): row count across all 12 months (7,001,619 flights)
- [`src/practice.py`](src/practice.py): first SQL practice queries (JFK delays, longest delays)
- [`src/airline_basics.py`](src/airline_basics.py): airline and airport comparisons behind the findings above
- [`src/year_overview.py`](src/year_overview.py): flights per day by month and on-time departures by airport, full year 2025