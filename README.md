# Personal Finance Data Warehouse
> Sample-data portfolio project by Ayush Kumar. Data in `data/` is clearly sample/realistic dummy data — replace it with real collected data before claiming production numbers.

## Problem
Where does money go each month, which category grows fastest, and is savings improving? Warehouse model over finance-tracker transactions.
## Architecture
```
sample_transactions.csv -> pandas ETL (clean/signed amount) -> SQLite star schema -> SQL analysis -> output CSVs -> Power BI
```
## Tables
- `fact_transactions` one row per transaction
- `dim_date`, `dim_category`
## How to run
```bash
pip install -r requirements.txt
python etl.py
```
Outputs land in `output/*.csv`; database file is created next to `etl.py`. SQL in `analysis_queries.sql` (SQLite syntax; MySQL notes inline) and `mysql_schema.sql`.
## What the ETL does
Extract CSV -> clean (dedupe by id, trim text, parse dates/numbers, handle missing values) -> transform (derived columns, split multi-value fields into bridge tables) -> load star schema -> run analysis queries -> export summary CSVs for Power BI/Excel.
## 60-second interview explanation
"Transactions come from a finance tracker export. Pandas dedupes, parses dates, and creates signed amount — positive for income, negative for expense. Data loads into a star schema with date and category dimensions. SQL gives category spend with JOIN and HAVING, monthly savings with a CTE, month-over-month expense change with LAG, top category per month with ROW_NUMBER, and running savings with a window SUM. Same pattern companies use for sales and finance reporting."
## Resume bullet (use only after you can explain it)
- Modelled finance transactions into a star schema (Python pandas, SQL); built monthly savings, category and running-total analysis using CTEs and window functions (LAG, ROW_NUMBER).
## Next steps
Connect a real data source, schedule with Airflow/cron, add data-quality tests, build Power BI dashboard from `output/` CSVs.
