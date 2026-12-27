#!/bin/zsh
# Download the NYC TLC yellow taxi files for 2025 and the zone lookup from the official
# TLC CloudFront host into ./data/taxi. About 0.8 GB.
set -u
cd "$(dirname "$0")"
mkdir -p data/taxi
BASE=https://d37ci6vzurychx.cloudfront.net
curl -sfL --retry 3 -o data/taxi/taxi_zone_lookup.csv $BASE/misc/taxi_zone_lookup.csv || echo "FAIL zone lookup"
for m in 01 02 03 04 05 06 07 08 09 10 11 12; do
  f=data/taxi/yellow_tripdata_2025-$m.parquet
  [ -s $f ] || curl -sfL --retry 3 -o $f $BASE/trip-data/yellow_tripdata_2025-$m.parquet || echo "FAIL $f"
done
echo "checking against data_manifest.csv"
tail -n +2 data_manifest.csv | grep '^taxi/' | while IFS=, read -r f bytes sha; do
  got=$(shasum -a 256 "data/$f" 2>/dev/null | cut -d" " -f1)
  [ "$got" = "$sha" ] || echo "DIFFERENT: $f (the file changed since our run, answers may differ slightly)"
done
echo "done"
