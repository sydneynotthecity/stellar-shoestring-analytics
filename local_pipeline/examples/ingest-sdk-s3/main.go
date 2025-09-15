package main

import (
	"context"
	"fmt"
	"io"
	"log"
	"os"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/config"
	"github.com/aws/aws-sdk-go-v2/service/s3"
)

func main() {
	ctx := context.Background()

	// Public AWS Open Data bucket for Stellar ledgers (pubnet)
	bucket := getenv("BUCKET", "aws-public-blockchain")
	// Keep the prefix broad to start; you can narrow it.
	// e.g., "v1.1/stellar/ledgers/pubnet/"
	prefix := getenv("PREFIX", "v1.2/stellar/ledgers/pubnet/")

	// Anonymous access for public bucket
	cfg, err := config.LoadDefaultConfig(ctx,
		config.WithRegion("us-east-1"),
		config.WithCredentialsProvider(aws.AnonymousCredentials{}),
	)
	check(err)
	s3c := s3.NewFromConfig(cfg)

	// List a few objects (tune MaxKeys as you like)
	lo, err := s3c.ListObjectsV2(ctx, &s3.ListObjectsV2Input{
		Bucket:  &bucket,
		Prefix:  &prefix,
		MaxKeys: 5,
	})
	check(err)

	for _, obj := range lo.Contents {
		key := *obj.Key
		fmt.Println("processing:", key)

		out, err := s3c.GetObject(ctx, &s3.GetObjectInput{
			Bucket: &bucket, Key: &key,
		})
		check(err)

		// Hand bytes to your ingest pipeline / processors.
		// Replace with real LCM/XDR parsing + row emission.
		check(processStream(out.Body))
		out.Body.Close()
	}
}

func processStream(r io.Reader) error {
	// TODO: Replace with Ingest SDK + processors.
	// Docs (start here): https://developers.stellar.org/docs/data/indexers/build-your-own/ingest-sdk
	// Example idea:
	//   - decode LedgerCloseMeta frames from r
	//   - iterate changes/transactions
	//   - write out your own Parquet/CSV rows
	n, _ := io.Copy(io.Discard, r)
	fmt.Printf("read %d bytes\n", n)
	return nil
}

func getenv(k, d string) string {
	if v := os.Getenv(k); v != "" {
		return v
	}
	return d
}
func check(err error) {
	if err != nil {
		log.Fatal(err)
	}
}
