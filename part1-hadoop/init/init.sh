#!/usr/bin/env bash
set -euo pipefail

wait_for() {
  local desc="$1"; shift
  for _ in $(seq 1 60); do
    if "$@" > /dev/null 2>&1; then return 0; fi
    sleep 2
  done
  echo "Timeout waiting for: $desc" >&2
  return 1
}

wait_for "3 live datanodes" bash -c 'hdfs dfsadmin -report 2>/dev/null | grep -q "Live datanodes (3)"'
wait_for "safe mode off" bash -c 'hdfs dfsadmin -safemode get 2>/dev/null | grep -q "Safe mode is OFF"'

hdfs dfs -mkdir -p /input
if hdfs dfs -test -e /input/events.csv; then
  echo "/input/events.csv already in HDFS, skipping upload"
else
  hdfs dfs -put /opt/data/events.csv /input/events.csv
fi
hdfs dfs -ls -h /input
echo "Init done!"