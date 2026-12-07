#!/bin/sh
# Print a PDF's text page by page with "=== PAGE n ===" markers, so every fact can be cited by page.
# Usage: pdf_pages.sh file.pdf
set -eu
f="$1"
n=$(pdfinfo "$f" | awk '/^Pages:/ {print $2}')
i=1
while [ "$i" -le "$n" ]; do
  echo "=== PAGE $i of $n ==="
  pdftotext -layout -f "$i" -l "$i" "$f" -
  i=$((i + 1))
done
