cd local_pipeline/examples/ingest-sdk-s3
go mod tidy

# (Optional) narrow the prefix if you want fewer/larger files:
# export PREFIX="v1.2/stellar/ledgers/pubnet/"

go run .
