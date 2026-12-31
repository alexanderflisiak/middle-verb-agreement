#!/usr/bin/env bash
# Rebuild tables, analyses and figures from the committed raw scores and compare. No model runs.
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/mainstudy" "$tmp/tense_words" "$tmp/newer_models"
cp -r analysis/tables "$tmp/tables_before"
status=0

echo "Tables and stated ranges"
(cd analysis && python3 make_tables.py >/dev/null && python3 check_numbers.py >/dev/null)
diff -rq "$tmp/tables_before" analysis/tables || status=1

echo "Main study"
(cd mainstudy && python3 analyze.py results/raw "$tmp/mainstudy" --mixed results/mixed.csv >/dev/null)
echo "Follow-up"
(cd tense_words && python3 analyze.py results/raw "$tmp/tense_words" --mixed results/mixed.csv >/dev/null)
echo "Added run"
(cd newer_models && python3 analyze.py results/raw "$tmp/newer_models" results/mixed.csv >/dev/null)

for study in mainstudy tense_words newer_models; do
  for new in "$tmp/$study"/*.csv; do
    old="$study/results/$(basename "$new")"
    cmp -s "$new" "$old" || { echo "differs: $old"; status=1; }
  done
done

if command -v Rscript >/dev/null; then
  echo "Figures"
  Rscript figures/make_figures.R >/dev/null
fi

if [ "$status" = 0 ]; then echo "All results match the committed files."; else echo "Some results differ."; fi
exit "$status"
