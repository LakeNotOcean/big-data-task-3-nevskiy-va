#!/usr/bin/env python3
"""Демонстрация истечения TTL блокировки и защиты от освобождения чужого лока

Запуск: python demo_expiry.py
"""
import time

import redis

from lock import RedisLock


def main():
    client = redis.Redis(decode_responses=True)
    client.ping()
    a = RedisLock(client, "demo", ttl_ms=1000, wait_timeout_s=0.3)
    b = RedisLock(client, "demo", ttl_ms=1000, wait_timeout_s=0.3)

    print("A acquire:", a.acquire())
    print("B acquire while A holds:", b.acquire())
    print("A died without release, waiting 1.2s for TTL...")
    time.sleep(1.2)
    print("B acquire after TTL:", b.acquire())
    print("A release:", a.release())
    print("B release:", b.release())


if __name__ == "__main__":
    main()