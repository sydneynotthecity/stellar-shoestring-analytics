-- Export Data from Hubble
-- This example exports token transfers from the `crypto_stellar.crypto_stellar.token_transfers_raw` table
-- to Parquet files in a Google Cloud Storage bucket.
-- It filters for transfers that occurred on or after January 1, 2025,
-- and only includes events with topics 'mint', 'burn', or 'clawback'.

-- This query is runnable in the BigQuery console.
-- Make sure to replace the `uri` option with your own GCS bucket path.
EXPORT DATA OPTIONS(
  uri='gs://<bucket>/token-transfers-*.parquet',
  format='PARQUET',
  compression='ZSTD',
  overwrite=true
) AS
SELECT * 
FROM `crypto-stellar.crypto_stellar.token_transfers_raw`
WHERE closed_at >= '2025-01-01'
AND event_topic in ('mint', 'burn', 'clawback');