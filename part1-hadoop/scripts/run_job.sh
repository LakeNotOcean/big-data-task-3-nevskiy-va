#!/usr/bin/env bash
# Для запуска через client-контейнера
#   docker compose run --rm client bash /opt/scripts/run_job.sh [no_combiner|combiner|both] [tag]
# Результаты в /opt/output (на хосте ./output/).
set -euo pipefail

MODE="${1:-both}"
TAG="${2:-}"
JAR=$(ls /opt/hadoop/share/hadoop/tools/lib/hadoop-streaming-*.jar)
mkdir -p /opt/output

run_one() {
  local mode="$1"
  local out="/output/events_${mode}${TAG}"
  local args=(jar "$JAR"
    -files /opt/mapreduce/mapper.py,/opt/mapreduce/reducer.py
    -mapper "python mapper.py"
    -reducer "python reducer.py"
    -input /input/events.csv
    -output "$out")
  if [ "$mode" = "combiner" ]; then
    args+=(-combiner "python reducer.py")
  fi
  hdfs dfs -rm -r -f "$out" > /dev/null 2>&1 || true
  hadoop "${args[@]}" 2>&1 | tee "/opt/output/job_${mode}${TAG}.log"
  hdfs dfs -getmerge "$out" "/opt/output/result_${mode}${TAG}.tsv"
  echo "Result: /opt/output/result_${mode}${TAG}.tsv"
}

case "$MODE" in
  no_combiner|combiner) run_one "$MODE" ;;
  both) run_one no_combiner; run_one combiner ;;
  *) echo "Usage: run_job.sh [no_combiner|combiner|both] [tag]" >&2; exit 1 ;;
esac