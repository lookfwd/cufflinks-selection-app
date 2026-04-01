#!/usr/bin/env python3
"""
Upload cufflink images and metadata to S3 for the Oracle's catalog.

Usage:
    python upload_catalog.py <bucket_name> <directory_of_cufflink_images>

Directory structure expected:
    cufflinks/
        silver_knots.jpg
        silver_knots.json     # optional metadata sidecar
        onyx_rounds.png
        onyx_rounds.json
        ...

Metadata JSON format:
{
    "name": "Silver Celtic Knots",
    "material": "Sterling Silver",
    "color": "Antique Silver",
    "description": "Intricate Celtic knot pattern, matte finish with polished highlights"
}

If no .json sidecar exists, the filename (minus extension) is used as the name.
"""

import json
import os
import sys

import boto3


SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

CONTENT_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}


def upload_catalog(bucket_name: str, directory: str) -> None:
    s3 = boto3.client("s3")

    if not os.path.isdir(directory):
        print(f"Error: {directory} is not a directory")
        sys.exit(1)

    uploaded = 0
    for filename in sorted(os.listdir(directory)):
        name, ext = os.path.splitext(filename)
        ext = ext.lower()

        if ext not in SUPPORTED_EXTENSIONS:
            continue

        filepath = os.path.join(directory, filename)
        s3_key = f"cufflinks/{filename}"

        # Upload image
        content_type = CONTENT_TYPES[ext]
        print(f"Uploading {filename} -> s3://{bucket_name}/{s3_key}")
        s3.upload_file(
            filepath, bucket_name, s3_key,
            ExtraArgs={"ContentType": content_type},
        )

        # Upload metadata sidecar if exists
        meta_filename = f"{name}.json"
        meta_filepath = os.path.join(directory, meta_filename)
        if os.path.exists(meta_filepath):
            meta_key = f"cufflinks/{meta_filename}"
            print(f"  + metadata: {meta_filename} -> s3://{bucket_name}/{meta_key}")
            s3.upload_file(
                meta_filepath, bucket_name, meta_key,
                ExtraArgs={"ContentType": "application/json"},
            )
        else:
            # Create minimal metadata from filename
            metadata = {
                "name": name.replace("_", " ").replace("-", " ").title(),
                "material": "unknown",
                "color": "unknown",
                "description": "",
            }
            meta_key = f"cufflinks/{name}.json"
            print(f"  + auto-generated metadata: {meta_key}")
            s3.put_object(
                Bucket=bucket_name,
                Key=meta_key,
                Body=json.dumps(metadata, indent=2),
                ContentType="application/json",
            )

        uploaded += 1

    print(f"\nUploaded {uploaded} cufflink(s) to s3://{bucket_name}/cufflinks/")
    print("The Oracle's catalog has been enriched.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <bucket_name> <directory_of_cufflink_images>")
        print(f"Example: {sys.argv[0]} my-cufflink-bucket ./my_cufflinks/")
        sys.exit(1)

    upload_catalog(sys.argv[1], sys.argv[2])
