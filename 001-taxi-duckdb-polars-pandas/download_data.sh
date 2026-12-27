#!/bin/zsh
# Download the NYC TLC yellow taxi files (2023-01 to 2025-12) and the zone lookup
# from the official TLC CloudFront host into ./data. About 2.1 GB.
# Then check them against data_manifest.csv (TLC sometimes republishes a month).
set -u
cd "$(dirname "$0")"
mkdir -p data/yellow
BASE=https://d37ci6vzurychx.cloudfront.net
curl -sfL --retry 3 -o data/taxi_zone_lookup.csv $BASE/misc/taxi_zone_lookup.csv || echo "FAIL zone lookup"
for y in 2023 2024 2025; do for m in 01 02 03 04 05 06 07 08 09 10 11 12; do
  f=data/yellow/yellow_tripdata_$y-$m.parquet
  [ -s $f ] || curl -sfL --retry 3 -o $f $BASE/trip-data/yellow_tripdata_$y-$m.parquet || echo "FAIL $f"
done; done
echo "checking against data_manifest.csv"
bad=0
tail -n +2 data_manifest.csv | while IFS=, read -r f bytes sha; do
  got=$(shasum -a 256 "data/$f" 2>/dev/null | cut -d" " -f1)
  [ "$got" = "$sha" ] || { echo "DIFFERENT: $f (the file changed since our run, results may differ slightly)"; bad=1; }
done
echo "done"
