import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from google.cloud import storage
import duckdb
from tqdm import tqdm
import argparse

def list_parquet_files(bucket_name, prefix=""):
    """List all parquet files in the specified GCS bucket and prefix."""
    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)
    blobs = bucket.list_blobs(prefix=prefix)
    return [blob for blob in blobs if blob.name.endswith('.parquet')]

def download_blob(blob, local_dir):
    """Download a single blob from GCS."""
    local_path = os.path.join(local_dir, os.path.basename(blob.name))
    blob.download_to_filename(local_path)
    return local_path

def download_parquet_files(bucket_name, prefix="", local_dir="data", max_workers=8):
    """Download parquet files from GCS in parallel."""
    # Create local directory if it doesn't exist
    os.makedirs(local_dir, exist_ok=True)
    
    # List all parquet files
    blobs = list_parquet_files(bucket_name, prefix)
    total_files = len(blobs)
    print(f"Found {total_files} parquet files to download")
    
    # Download files in parallel
    downloaded_files = []
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Create a dictionary of futures
        future_to_blob = {
            executor.submit(download_blob, blob, local_dir): blob.name 
            for blob in blobs
        }
        
        # Process completed downloads with progress bar
        with tqdm(total=total_files, desc="Downloading files") as pbar:
            for future in as_completed(future_to_blob):
                blob_name = future_to_blob[future]
                try:
                    local_path = future.result()
                    downloaded_files.append(local_path)
                    pbar.update(1)
                except Exception as e:
                    print(f"Error downloading {blob_name}: {str(e)}")
    
    return downloaded_files

def load_into_duckdb(downloaded_files, db_path="analysis.duckdb", table_name="parquet_data"):
    """Load downloaded parquet files into DuckDB."""
    print(f"\nLoading {len(downloaded_files)} files into DuckDB...")
    
    # Connect to DuckDB
    con = duckdb.connect(db_path)
    
    # Create a table from the first file to get the schema
    first_file = downloaded_files[0]
    con.execute(f"""
        CREATE TABLE IF NOT EXISTS {table_name} AS 
        SELECT * FROM read_parquet('{first_file}')
        WHERE 1=0
    """)
    
    # Load all files in batches
    batch_size = 100
    for i in range(0, len(downloaded_files), batch_size):
        batch = downloaded_files[i:i + batch_size]
        files_str = "','".join(batch)
        con.execute(f"""
            INSERT INTO {table_name}
            SELECT * FROM read_parquet('{files_str}')
        """)
    
    # Get row count
    row_count = con.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
    print(f"Successfully loaded {row_count:,} rows into table '{table_name}'")
    
    return con

def main():
    parser = argparse.ArgumentParser(description="Download Parquet files from GCS and load into DuckDB")
    parser.add_argument("bucket_path", help="GCS bucket path (format: bucket-name/prefix)")
    parser.add_argument("--local-dir", default="data", help="Local directory to store downloaded files")
    parser.add_argument("--db-path", default="analysis.duckdb", help="Path to DuckDB database file")
    parser.add_argument("--table-name", default="parquet_data", help="Name of the table in DuckDB")
    parser.add_argument("--max-workers", type=int, default=8, help="Maximum number of parallel downloads")
    
    args = parser.parse_args()
    
    # Split bucket path into bucket name and prefix
    parts = args.bucket_path.split('/', 1)
    bucket_name = parts[0]
    prefix = parts[1] if len(parts) > 1 else ""
    
    # Download files
    downloaded_files = download_parquet_files(
        bucket_name, 
        prefix=prefix,
        local_dir=args.local_dir,
        max_workers=args.max_workers
    )
    
    if not downloaded_files:
        print("No files were downloaded. Exiting.")
        return
    
    # Load into DuckDB
    con = load_into_duckdb(
        downloaded_files,
        db_path=args.db_path,
        table_name=args.table_name
    )
    
    # Keep connection open for user to explore
    return con

if __name__ == "__main__":
    con = main()
