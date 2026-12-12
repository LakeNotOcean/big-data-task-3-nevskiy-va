#!/usr/bin/env python3
"""Нагрузочный тест распределённой блокировки: воркеры инкрементят общий счётчик.

Пример: python load_test.py --workers 8 --iterations 1000
Критическая секция намеренно неатомарна (GET -> +1 -> SET): с блокировкой
счётчик сойдётся, с --no-lock ожидаются потерянные обновления.
"""
import argparse
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import redis

from lock import RedisLock

COUNTER_KEY = "counter"


def critical_section(client):
    value = int(client.get(COUNTER_KEY) or 0)
    client.set(COUNTER_KEY, value + 1)


def worker(client, iterations, use_lock):
    lock = RedisLock(client, COUNTER_KEY) if use_lock else None
    ops = 0
    failed = 0
    for _ in range(iterations):
        if lock is None:
            critical_section(client)
            ops += 1
            continue
        if not lock.acquire():
            failed += 1
            continue
        try:
            critical_section(client)
            ops += 1
        finally:
            lock.release()
    return ops, failed


def main():
    p = argparse.ArgumentParser(description="Redis distributed lock load test")
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--iterations", type=int, default=1000)
    p.add_argument("--no-lock", action="store_true")
    p.add_argument("--host", default="localhost")
    p.add_argument("--port", type=int, default=6379)
    args = p.parse_args()

    client = redis.Redis(host=args.host, port=args.port, decode_responses=True)
    client.ping()
    client.set(COUNTER_KEY, 0)

    use_lock = not args.no_lock
    start = time.monotonic()
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(worker, client, args.iterations, use_lock)
                   for _ in range(args.workers)]
        results = [f.result() for f in futures]
    elapsed = time.monotonic() - start

    ops = sum(r[0] for r in results)
    failed = sum(r[1] for r in results)
    final = int(client.get(COUNTER_KEY))
    expected = args.workers * args.iterations
    mode = "no_lock" if args.no_lock else "lock"
    report = "\n".join([
        "mode: %s" % mode,
        "workers: %d, iterations: %d" % (args.workers, args.iterations),
        "operations: %d, failed acquires: %d" % (ops, failed),
        "elapsed: %.2f s, throughput: %.0f ops/s" % (elapsed, ops / elapsed),
        "counter: %d (expected %d)" % (final, expected),
        "result: %s" % ("OK" if final == expected else "LOST UPDATES"),
    ])
    print(report)
    out_dir = Path(__file__).resolve().parent / "output"
    out_dir.mkdir(exist_ok=True)
    (out_dir / ("load_%s.txt" % mode)).write_text(report + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()