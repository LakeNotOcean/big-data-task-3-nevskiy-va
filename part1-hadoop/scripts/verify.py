#!/usr/bin/env python3
"""Сравнение результатов MapReduce с data/stats.json и печатает counters из логов.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COUNTERS = ["Map output records", "Reduce input records", "BAD_LINES", "VALID_LINES"]


def load_result(path):
    rows = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        t, c, cents = line.split("\t")
        rows[t] = (int(c), int(cents))
    return rows


def load_counters(path):
    text = path.read_text(encoding="utf-8", errors="replace")
    out = {}
    for name in COUNTERS:
        m = re.search(re.escape(name) + r"=(\d+)", text)
        out[name] = int(m.group(1)) if m else None
    return out


def main():
    stats = json.loads((ROOT / "data" / "stats.json").read_text(encoding="utf-8"))
    expected = {t: (v["count"], v["amount_cents"]) for t, v in stats["types"].items()}
    ok = True
    for tag in ["no_combiner", "combiner"]:
        res_path = ROOT / "output" / ("result_%s.tsv" % tag)
        log_path = ROOT / "output" / ("job_%s.log" % tag)
        print("== %s ==" % tag)
        if not res_path.exists():
            print("MISSING: %s" % res_path)
            ok = False
            continue
        got = load_result(res_path)
        print("%-12s %10s %16s" % ("type", "count", "amount"))
        for t in sorted(expected):
            c, cents = got.get(t, (0, 0))
            mark = "OK" if (c, cents) == expected[t] else "MISMATCH"
            if mark != "OK":
                ok = False
            print("%-12s %10d %13d.%02d  %s" % (t, c, cents // 100, cents % 100, mark))
        if log_path.exists():
            counters = load_counters(log_path)
            for k in COUNTERS:
                print("  %s = %s" % (k, counters[k]))
            if counters["BAD_LINES"] != stats["bad_lines"]:
                print("  BAD_LINES MISMATCH (expected %d)" % stats["bad_lines"])
                ok = False
        else:
            print("  MISSING log: %s" % log_path)
            ok = False
        print()
    print("RESULT:", "OK" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()