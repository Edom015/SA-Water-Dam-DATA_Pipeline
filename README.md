# South African Dam Levels Pipeline

A data pipeline that collects weekly dam level data published by the South African
Department of Water and Sanitation (DWS), cleans it, stores it in PostgreSQL,
summarises it with SQL views, and shows it on a Streamlit dashboard.

## Tools
Python (pandas, requests), PostgreSQL, SQL, Streamlit (all free)

## Pipeline
1. `load_dams.py` downloads the weekly "State of Dams" table for each drainage region
2. It cleans the data and loads it into PostgreSQL (`dams` and `dam_levels` tables)
3. SQL views (`latest_levels`, `region_summary`, `lowest_dams`) summarise the latest week
4. `dashboard.py` displays the results

## Data cleaning
- Removes the `#` marker (latest available data) and converts values to numbers
- Drops the Total row, and the Photo and Indicators columns
- Keeps one row when a dam name appears twice in the same region
- Hides dams reporting 0% for both this week and last year from the "lowest dams" list, as this looks like missing data
- Safe to re-run: the same dam and week is updated, never duplicated

## How to run
1. Create a PostgreSQL database called `sa_water`
2. Run `schema.sql` in pgAdmin or psql
3. Copy `.env.example` to `.env` and fill in your database details
4. Install the libraries: `pip install -r requirements.txt`
5. Load the data: `python load_dams.py` (run it weekly to build up history)
6. Start the dashboard: `streamlit run dashboard.py`

## Data source
Department of Water and Sanitation, Weekly State of Dams report (dws.gov.za)

## Dashboard
![Dashboard](Dashboard.png)
