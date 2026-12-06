#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Streaming mapper: type -> (1, amount_cents); битые строки -> counter BAD_LINES.
"""
import sys

TYPES = frozenset(["view", "click", "add_to_cart", "purchase", "refund"])

bad = 0
valid = 0

for line in sys.stdin:
    fields = line.rstrip("\n").split(",")
    # проверки
    if fields[0] == "event_id":
        continue
    if len(fields) != 5 or fields[2] not in TYPES:
        bad += 1
        continue
    try:
        int(fields[1])
        cents = int(round(float(fields[4]) * 100))
    except (ValueError, OverflowError):
        bad += 1
        continue
    sys.stdout.write("%s\t1\t%d\n" % (fields[2], cents))
    valid += 1

sys.stderr.write("reporter:counter:Events,BAD_LINES,%d\n" % bad)
sys.stderr.write("reporter:counter:Events,VALID_LINES,%d\n" % valid)