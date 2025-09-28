import argparse, os
from pathlib import Path
from azure.storage.blob import BlobServiceClient

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--file", required=True)
    p.add_argument("--container", required=True)
    p.add_argument("--blob-path", required=True)
    args = p.parse_args()

    conn = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
    if not conn:
        raise SystemExit("AZURE_STORAGE_CONNECTION_STRING not set")

    bsc = BlobServiceClient.from_connection_string(conn)
    client = bsc.get_blob_client(container=args.container, blob=args.blob_path)
    with open(args.file, "rb") as f:
        client.upload_blob(f, overwrite=True)
    print(f"Uploaded {args.file} -> {args.container}/{args.blob_path}")

if __name__ == "__main__":
    main()
