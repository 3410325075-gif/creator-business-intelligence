#!/usr/bin/env python3
"""Descriptive, snapshot-aware creator content metrics. Standard library only."""
import argparse
import csv
import json
import statistics
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

KEYS = ("post_id", "account_id", "platform", "format", "published_at", "observed_at")
FIELDS = ("likes", "saves", "comments", "shares", "views", "impressions")
RATIO_FIELDS = {"saves_per_like": ("saves", "likes"), "likes_per_save": ("likes", "saves"),
                "comments_per_like": ("comments", "likes"), "shares_per_like": ("shares", "likes")}

def day(s):
    if not s:
        raise ValueError("missing date")
    return datetime.fromisoformat(s.replace("Z", "+00:00")).date() if "T" in s or " " in s else date.fromisoformat(s)

def number(s):
    if s is None or not s.strip():
        return None
    if not s.strip().isascii() or not s.strip().isdigit():
        raise ValueError(f"expected nonnegative integer or blank, got {s!r}")
    return int(s.strip())

def ratio(a, b):
    return a / b if a is not None and b is not None and b > 0 else None

def age_band(n):
    return next(label for bound, label in [(7,"0-7"), (30,"8-30"), (90,"31-90"), (180,"91-180"), (float("inf"),"181+")] if n <= bound)

def analyze(rows):
    groups, seen = defaultdict(list), set()
    for i, raw in enumerate(rows, 2):
        try:
            row = dict(raw)
            if any(not str(row.get(k) or "").strip() for k in KEYS):
                raise ValueError("missing required identity/date/format field")
            for k in KEYS:
                row[k] = row[k].strip()
            published, observed = day(row["published_at"]), day(row["observed_at"])
            age = (observed - published).days
            if age < 0:
                raise ValueError("observed_at precedes published_at")
            key = (row["platform"], row["account_id"], row["post_id"], row["observed_at"])
            if key in seen:
                raise ValueError("duplicate snapshot; reconcile before analysis")
            seen.add(key)
            row.update({k: number(raw.get(k)) for k in FIELDS})
            row["age_days"] = age
            row["age_band"] = age_band(age)
            row["ratios"] = {k: ratio(row[a], row[b]) for k,(a,b) in RATIO_FIELDS.items()}
            group = (row["platform"], row["account_id"], row["format"], str(observed), row["age_band"])
            groups[group].append(row)
        except (ValueError, TypeError) as exc:
            raise ValueError(f"CSV row {i}: {exc}") from exc
    result = []
    for key, items in sorted(groups.items()):
        # Multiple same-day snapshots of a post are not independent observations.
        ids = [r["post_id"] for r in items]
        if len(ids) != len(set(ids)):
            raise ValueError(f"multiple same-day snapshots {key}; choose a consistent snapshot time")
        summary, rankings = {}, {}
        for metric in FIELDS:
            valid = [r for r in items if r[metric] is not None]
            median = statistics.median(r[metric] for r in valid) if valid else None
            summary[metric] = {"valid_n": len(valid), "total_n": len(items), "median": median}
            rankings[metric] = [{"post_id": r["post_id"], "value": r[metric]} for r in sorted(valid, key=lambda r: (-r[metric], r["post_id"]))]
            for r in items:
                r.setdefault("relative_to_group_median", {})[metric] = ratio(r[metric], median)
        for metric in RATIO_FIELDS:
            valid = [r for r in items if r["ratios"][metric] is not None]
            rankings[metric] = [{"post_id": r["post_id"], "value": r["ratios"][metric]} for r in sorted(valid, key=lambda r: (-r["ratios"][metric], r["post_id"]))]
            summary[metric] = {"valid_n": len(valid), "total_n": len(items), "median": statistics.median(r["ratios"][metric] for r in valid) if valid else None}
        result.append({"group": dict(zip(("platform","account_id","format","observed_date","age_band"), key)),
                       "n": len(items), "summary": summary, "rankings": rankings, "rows": items})
    return {"limitations": ["Descriptive only: age bins are approximate, not causal control.",
                             "Snapshots across dates are separate; do not sum across groups.",
                             "Missing values are null; no automatic viral labels."], "groups": result}

def self_test():
    base = dict(account_id="demo", platform="test", format="text", published_at="2026-01-01", observed_at="2026-01-05")
    a = dict(base,post_id="a",likes="10",saves="20")
    b = dict(base,post_id="b",likes="0",saves="0")
    c = dict(base,post_id="c",likes="",saves="5")
    later = dict(a, observed_at="2026-02-01")
    out = analyze([a,b,c,later])
    g = out["groups"][0]
    assert len(out["groups"]) == 2 and g["n"] == 3
    assert g["summary"]["likes"] == {"valid_n":2,"total_n":3,"median":5.0}
    assert g["rows"][0]["ratios"]["saves_per_like"] == 2
    assert g["rows"][1]["ratios"]["saves_per_like"] is None
    assert g["rows"][2]["likes"] is None
    assert g["rows"][0]["relative_to_group_median"]["likes"] == 2
    for bad in [[a,a],[dict(a, likes="-1")],[dict(a,observed_at="2025-12-31")],[a,dict(a, observed_at="2026-01-05T12:00:00")]]:
        try:
            analyze(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid data accepted")
    print("Self-test passed: missing/zero, ratios, medians, snapshot groups, duplicate/invalid rows.")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv", nargs="?")
    p.add_argument("--out")
    p.add_argument("--self-test", action="store_true")
    a = p.parse_args()
    if a.self_test:
        self_test()
        return
    if not a.csv:
        p.error("CSV path required")
    try:
        with open(a.csv, encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames or not set(KEYS).issubset(reader.fieldnames):
                raise ValueError("required headers: " + ", ".join(KEYS))
            result = analyze(reader)
        s = json.dumps(result, ensure_ascii=False, indent=2)
        if a.out:
            Path(a.out).write_text(s + "\n", encoding="utf-8")
        else:
            print(s)
    except (OSError, ValueError) as exc:
        p.error(str(exc))

if __name__ == "__main__":
    main()
