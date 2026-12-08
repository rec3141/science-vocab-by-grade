#!/bin/bash
# Publish the explorer (web/index.html) and the current list to cryomics.org/science-vocab/.
set -euo pipefail
cd "$(dirname "$0")/.."
DEST=${1:-dreamhost:cryomics.org/science-vocab/}
rsync -a --chmod=F644,D755 web/index.html science_vocab_by_grade.csv LICENSE "$DEST"
echo "deployed to https://cryomics.org/science-vocab/"
