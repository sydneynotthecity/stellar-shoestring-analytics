# The Backroads
## a.k.a. Exporting Hubble Data

This example demonstrates how to export Stellar data from BigQuery, download it locally, and load it into DuckDB for fast, flexible analytics.

### Why Use This Approach?

- **Cost Control:** Avoid burning through Dune or BigQuery credits by downloading historical data once.
- **Flexibility:** Query your data locally as often as you want, without incurring cloud costs.
- **Performance:** DuckDB is optimized for analytics workloads and runs entirely on your machine.

### Workflow Overview

#### 1. Export Data from BigQuery

Use a SQL query to select the full table or a slice of data.
Example query: see `export_query.sql`.

#### 2. Download Data Locally (or not!)

Use the provided Python script (examples/download_and_load.py) to fetch the exported data from BigQuery and save it locally (CSV or Parquet).

Alternatively, to save on egress costs, you can keep the data in GCS and stand up a duckdb in a Jupyter notebook. Make sure to delete the GCS files once finished with your analysis to save on storage costs.

#### 3. Load Data into DuckDB

The script loads the downloaded data into DuckDB, a fast, in-process analytics database.

You can now run SQL queries on your data without cloud costs.

### Querying DuckDB

DuckDB is a popular open-source OLAP database designed for analytics:

- No server required; runs as a library or CLI.
- Excellent support for columnar formats (CSV, Parquet).
- [Learn more about DuckDB](https://duckdb.org/docs/stable/index).

### When to Use This Option

- You need to run frequent, flexible queries on historical data.
- You want to minimize cloud costs and maximize local performance.
- You prefer to work with familiar SQL tools and workflows.
