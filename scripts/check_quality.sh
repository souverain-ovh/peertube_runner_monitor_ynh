#!/bin/bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."

PYTHON=${PYTHON:-python3}
STAGE=$(mktemp -d)
trap 'rm -rf -- "$STAGE"' EXIT

"$PYTHON" -c '
import hashlib
import sys
import tomllib
import urllib.request
from pathlib import Path

source = tomllib.loads(Path("manifest.toml").read_text())["resources"]["sources"]["main"]

if sys.argv[1]:
    data = Path(sys.argv[1]).read_bytes()
else:
    if not source["url"].startswith("https://"):
        sys.exit("Une URL HTTPS publique est requise pour la CI.")
    with urllib.request.urlopen(source["url"], timeout=60) as response:
        data = response.read()

if hashlib.sha256(data).hexdigest() != source["sha256"]:
    sys.exit("SHA256 incorrect")

Path(sys.argv[2]).write_bytes(data)
print("Archive source : SHA256 conforme")
' "${1:-}" "$STAGE/source.tar.gz"

mkdir "$STAGE/source"

tar -xzf "$STAGE/source.tar.gz" \
  -C "$STAGE/source" --strip-components=1

export PYTHONPATH="$STAGE/source"
export PYTHONDONTWRITEBYTECODE=1

"$PYTHON" -m ruff check scripts tests
"$PYTHON" -m ruff format --check scripts tests
"$PYTHON" -m unittest discover -s tests -p 'test_*.py'
