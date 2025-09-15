# The ✨ Open ✨ Road
## a.k.a. Local Pipeline (DIY ETL + DuckDB)

### What You'll Build

![alt text](image.png)

A minimal, end-to-end setup that:

- ingests raw txmeta (LedgerCloseMeta XDR) from a public data lake or a self-hosted data lake.
- transforms data with either the [stellar-etl](https://github.com/stellar/stellar-etl) CLI (fastest path) or custom code using the [ingest SDK](https://developers.stellar.org/docs/data/indexers/build-your-own/ingest-sdk) + [processors](https://developers.stellar.org/docs/data/indexers/build-your-own/processors) from Stellar's Go SDK (maximum control).
- analyzes data locally in [DuckDB](https://duckdb.org/docs/stable/index) (single-file OLAP DB, great Parquet support)


### Ingesting Raw Data

You have two data source options:

#### 1. Public AWS Open Data lake (recommended to start)

Stellar publishes a free, public txmeta data lake via AWS Open Data at:

`s3://aws-public-blockchain/v1.2/stellar/ledgers/pubnet`

See [Data Lake Integration docs](https://developers.stellar.org/docs/data/apis/rpc/admin-guide/data-lake-integration?utm_source=chatgpt.com) for details on structure & consumption. 

#### 2. Run your own indexer (Galexie) to self-host a Data Lake

If you need to host raw data yourself (e.g., compliance/locality), run [Galexie](https://developers.stellar.org/docs/data/indexers/build-your-own/galexie), which extracts, processes, and exports ledger metadata to your choice cloud provider (GCS/S3) so you can operate a private data lake.

### Transforming Data

Data hosted in the Data Lake is untransformed, raw XDR. In order to use it, you'll need to deserialize it and transform it to a human-readable schema. 

#### 1. Quickstart with `stellar-etl` CLI

`stellar-etl` provides [commands](https://github.com/stellar/stellar-etl/blob/master/README.md#command-reference), like `export_ledger_entry_changes`, to parse raw XDR files, producing structured outputs you can load into DuckDB. Today the CLI datastore supports GCS (see README).

> ⚠️ Note on S3 support with stellar-etl CLI 
> The CLI currently does not read from S3 buckets; S3 ingestion support is tracked [here](https://github.com/stellar/stellar-etl/issues/350). Until that lands, use GCS with stellar-etl, or use the Ingest SDK directly for S3 (below).

#### 2. Maximum control with ingest SDK + processors (Go)

For bespoke transforms, build a tiny Go app with the Ingest SDK (github.com/stellar/go/ingest) and processor packages (github.com/stellar/go/ingest/processors/...). This lets you parse txmeta, implement your own transforms, and write Parquet (or anything else). This option is not as turnkey as quickstart with `stellar-etl` CLI. You'll need to connect a LedgerBackend to a processor and write your own code to export the data in the relevant file format.

### Loading Data: DuckDB (and why we use it)

Why has duck db gained popularity?

- It's great for laptops and local analytics. The db is in-process, no server to run.
- It's fast! Vectorized execution + columnar OLAP = 🚀
- The ergonomics are nice. The duckdb library has a CLI + bindings for python/R/Node/ODBC

Learn more at [Why DuckDB](https://duckdb.org/why_duckdb.html).

### Putting it Together

#### `stellar-etl` CLI

There’s a runnable example script in this folder: `local_pipeline.sh`
It installs Go + DuckDB, builds stellar-etl, runs an export, and loads results into DuckDB.

To run the script, you'll need to set your own datastore path and ledger range: 

```
# GCS (supported by stellar-etl CLI today)
export DATASTORE_PATH="gs://<your-bucket-or-folder>"
export START_LEDGER=50000000
export END_LEDGER=50001024
```

Then run:

```
chmod +x ./local_pipeline.sh
./local_pipeline.sh
```

#### Pure-S3 path (Ingest SDK only)

If you want to work directly from the AWS Open Data S3 bucket, use the Ingest SDK approach until stellar-etl supports S3. For example:

1. Verify access & explore objects:

```
aws s3 ls s3://aws-public-blockchain/v1.1/stellar/ledgers/pubnet/ --no-sign-request
# (Public dataset; set AWS creds if your setup requires them)
```

2. Write a small Go program that:
 - Lists the S3 keys for the ledger range you care about
 - Streams each object’s bytes and feeds them into your ingest readers/processors
 - Writes out your own Parquet files (e.g., via Arrow/Parquet libraries)

 See the `ingest_sdk.go` for more details.

 Where to plug in the real processing

Inside `processStream`, swap the placeholder with your Ingest SDK flow (e.g., parse `LedgerCloseMeta` frames, walk transactions/changes, and write your rows). The Ingest SDK + processor docs show the relevant readers and patterns to adapt.

### Query duckdb

Once you’ve loaded Parquet into a DuckDB table (the script shows how), you can run queries like:

```
-- Supply over time for a specific asset (example only)
select
    sum(case
        when event_topic = 'mint' then amount
        when event_topic = 'clawback' then -amount
        when event_topic = 'burn' then -amount
        else 0 end
    ) as total_supply
from token_transfers
where 
    closed_at >= '2025-01-01' 
    and closed_at < '2025-07-16'
    and asset_code = 'TESOURO'
    and asset_issuer = 'GCRYUGD5NVARGXT56XEZI5CIFCQETYHAPQQTHO2O3IQZTHDH4LATMYWC';
```

Et voila! Now you have a local data pipeline that fuels analytics