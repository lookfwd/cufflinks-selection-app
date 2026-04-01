#!/usr/bin/env bash
#
# Bundle all source files into a single file.
# Usage: ./bundle.sh [output_file]
# Default output: bundle.txt

set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
OUTPUT="${1:-$ROOT/bundle.txt}"

SOURCE_FILES=(
  "cdk/bin/app.ts"
  "cdk/lib/cufflink-oracle-stack.ts"
  "cdk/package.json"
  "cdk/tsconfig.json"
  "cdk/cdk.json"
  "lambda/handler.py"
  "lambda/requirements.txt"
  "scripts/upload_catalog.py"
  "README.md"
  ".gitignore"
)

> "$OUTPUT"

for file in "${SOURCE_FILES[@]}"; do
  filepath="$ROOT/$file"
  if [[ -f "$filepath" ]]; then
    echo "=== $file ===" >> "$OUTPUT"
    echo "" >> "$OUTPUT"
    cat "$filepath" >> "$OUTPUT"
    echo "" >> "$OUTPUT"
  else
    echo "Warning: $file not found, skipping" >&2
  fi
done

echo "Bundled ${#SOURCE_FILES[@]} files into $OUTPUT"
