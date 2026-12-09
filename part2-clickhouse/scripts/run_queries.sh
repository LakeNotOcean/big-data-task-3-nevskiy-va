#!/usr/bin/env bash
# запуск от имени analyst_ro; запросы в scripts/queries/*.sql, результаты в ./output/*.txt
set -euo pipefail
cd "$(dirname "$0")/.."

CH_ANALYST_PASSWORD="${CH_ANALYST_PASSWORD:-analyst_secret}"
mkdir -p output

for f in scripts/queries/*.sql; do
  name="$(basename "$f" .sql)"
  echo "$name"
  docker compose exec -T clickhouse clickhouse-client \
    --user analyst_ro --password "$CH_ANALYST_PASSWORD" \
    --format PrettyCompactMonoBlock < "$f" | tee "output/${name}.txt"
  echo
done