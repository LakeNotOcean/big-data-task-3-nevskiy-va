#!/usr/bin/env bash
# запуск от имени analyst_ro
# результаты в ./output/*.txt 
set -euo pipefail
cd "$(dirname "$0")/.."

CH_ANALYST_PASSWORD="${CH_ANALYST_PASSWORD:-analyst_secret}"
mkdir -p output

run_q() {
  local name="$1" query="$2"
  echo "== $name =="
  docker compose exec -T clickhouse clickhouse-client \
    --user analyst_ro --password "$CH_ANALYST_PASSWORD" \
    --format PrettyCompactMonoBlock \
    --query "$query" | tee "output/${name}.txt"
  echo
}

# число событий по event_type и toStartOfHour
run_q query_a_events_by_type_hour \
  "SELECT event_type, toStartOfHour(event_time) AS hour, count() AS events
   FROM events
   GROUP BY event_type, hour
   ORDER BY hour DESC, event_type ASC
   LIMIT 15"

# топ-10 пользователей по сумме amount среди purchase
run_q query_b_top10_purchase \
  "SELECT user_id, sum(amount) AS total_amount, count() AS purchases
   FROM events
   WHERE event_type = 'purchase'
   GROUP BY user_id
   ORDER BY total_amount DESC
   LIMIT 10"

# квантили amount (0.5, 0.9, 0.99) по странам
run_q query_c_quantiles_by_country \
  "SELECT country, quantiles(0.5, 0.9, 0.99)(amount) AS amount_quantiles
   FROM events
   GROUP BY country
   ORDER BY country"
