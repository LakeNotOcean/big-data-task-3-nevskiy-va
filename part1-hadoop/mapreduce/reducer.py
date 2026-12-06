#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Streaming reducer/combiner: суммирует count и amount_cents по типу события.
Операция ассоциативна, по этой причине один скрипт годится и как combiner.
"""
import sys

cur = None
count = 0
cents = 0

for line in sys.stdin:
    key, c, a = line.rstrip("\n").split("\t")
    if key != cur:
        if cur is not None:
            sys.stdout.write("%s\t%d\t%d\n" % (cur, count, cents))
        cur, count, cents = key, 0, 0
    count += int(c)
    cents += int(a)
if cur is not None:
    sys.stdout.write("%s\t%d\t%d\n" % (cur, count, cents))