#!/usr/bin/env python3
"""Генератор CSV событий для HDFS.

Использование: python generate_events.py --target-mb 220 --seed 42
"""
import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

TYPES = ["view", "click", "add_to_cart", "purchase", "refund"]
WEIGHTS = [0.55, 0.25, 0.10, 0.07, 0.03]
ZERO_AMOUNT = {"view", "click"}
START = datetime(2026, 9, 1, tzinfo=timezone.utc)
SPAN_SECONDS = 91 * 24 * 3600
BAD_RATE = 0.001
CHUNK = 50000


def make_bad(rng, event_id, user_id, ts):
    kind = rng.randrange(3)
    if kind == 0:
        return f"{event_id},{user_id},purchase,{ts}"
    if kind == 1:
        return f"{event_id},{user_id},purchase,{ts},oops"
    return f"{event_id},{user_id},,{ts},10.00"


def main():
    p = argparse.ArgumentParser(description="Generate events CSV for HDFS")
    p.add_argument("--target-mb", type=int, default=220)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--out-dir", type=Path,
                   default=Path(__file__).resolve().parent.parent / "data")
    args = p.parse_args()

    rng = random.Random(args.seed)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = args.out_dir / "events.csv"
    target = args.target_mb * 1024 * 1024

    stats = {t: {"count": 0, "amount_cents": 0} for t in TYPES}
    bad = 0
    valid = 0
    event_id = 0

    with open(csv_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("event_id,user_id,type,produced_at,amount\n")
        while f.tell() < target:
            chunk = []
            for _ in range(CHUNK):
                event_id += 1
                user_id = rng.randint(1, 100000)
                ts = (START + timedelta(seconds=rng.randrange(SPAN_SECONDS))).strftime("%Y-%m-%dT%H:%M:%S")
                if rng.random() < BAD_RATE:
                    chunk.append(make_bad(rng, event_id, user_id, ts))
                    bad += 1
                    continue
                t = rng.choices(TYPES, WEIGHTS)[0]
                cents = 0 if t in ZERO_AMOUNT else int(rng.lognormvariate(3.0, 1.0) * 100)
                chunk.append(f"{event_id},{user_id},{t},{ts},{cents // 100}.{cents % 100:02d}")
                stats[t]["count"] += 1
                stats[t]["amount_cents"] += cents
                valid += 1
            f.write("\n".join(chunk) + "\n")

    summary = {
        "seed": args.seed,
        "file_bytes": csv_path.stat().st_size,
        "valid_lines": valid,
        "bad_lines": bad,
        "types": stats,
    }
    (args.out_dir / "stats.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"{csv_path}: {summary['file_bytes'] / 1024 / 1024:.1f} MiB, valid={valid}, bad={bad}")


if __name__ == "__main__":
    main()