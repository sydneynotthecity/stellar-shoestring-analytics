#!/bin/sh

## This local setup works on a Mac with Homebrew installed
## It installs golang, duckdb, clones stellar-etl repo, builds it, and runs a sample export
## Install golang
brew install go

## Install duckdb
brew install duckdb

## Clone and build stellar-etl locally
git clone https://github.com/stellar/stellar-etl.git
cd stellar-etl
go build

## Export token transfers from txmeta data lake
## This example pulls from a GCS bucket
## We are working on adding S3 support:https://github.com/stellar/stellar-etl/issues/350

./stellar-etl export_ledger_entry_changes --export-ttp --datastore-path $DATASTORE_PATH \\
-s $START_LEDGER -e $END_LEDGER --write-parquet


## Create a duckdb database and import the parquet files we just created
duckdb mydb.duckdb -c "CREATE OR REPLACE TABLE token_transfers AS SELECT * FROM read_parquet('changes_output/*-ttp_core_events.parquet');"

## Open the db with
duckdb mydb.duckdb

# Query the table we just created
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