#!/usr/bin/env python3
"""Split explicitly mapped CSV tables into independent account research inputs. Local only."""
import argparse
import csv
import json
from pathlib import Path

ALIASES = {
    "account_id": ("account_id", "博主ID", "账号ID"),
    "platform": ("platform", "平台"),
    "name": ("name", "博主昵称", "账号名称"),
    "post_id": ("post_id", "笔记ID", "作品ID", "内容ID"),
    "published_at": ("published_at", "发布时间", "发布日期"),
    "observed_at": ("observed_at", "采集时间", "数据采集时间"),
    "format": ("format", "内容形式", "笔记类型"),
    "likes": ("likes", "点赞数", "点赞"),
    "saves": ("saves", "收藏数", "收藏"),
    "comments": ("comments", "评论数", "评论"),
    "shares": ("shares", "分享数", "分享"),
    "views": ("views", "播放量"),
    "impressions": ("impressions", "曝光量"),
    "title": ("title", "笔记标题", "作品标题"),
    "url": ("url", "笔记链接", "作品链接"),
    "followers": ("followers", "粉丝数"),
    "post_count": ("post_count", "笔记数", "作品数"),
    "likes_and_saves": ("likes_and_saves", "获赞与收藏"),
    "profile_url": ("profile_url", "博主链接", "账号链接"),
}
METRICS_KEYS = ("post_id", "account_id", "platform", "format", "published_at", "observed_at")

def read_table(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f)
        if not r.fieldnames or len(r.fieldnames) != len(set(r.fieldnames)) or any(not h for h in r.fieldnames):
            raise ValueError(f"Invalid or duplicate CSV headers: {path}")
        headers = r.fieldnames
        rows = []
        for i, raw in enumerate(r, 1):
            if None in raw or any(v is None for v in raw.values()):
                raise ValueError(f"Malformed row {i}: {path}")
            # Row numbers are 1-based records AFTER the header, preserving exported order.
            rows.append((i, raw))
    return headers, rows

def normalize(headers, raw, platform):
    mapped = {}
    for key, aliases in ALIASES.items():
        present = [h for h in aliases if h in headers]
        vals = {raw[h].strip() for h in present if raw[h].strip()}
        if len(vals) > 1:
            raise ValueError(f"Conflicting columns for {key}; reconcile explicitly")
        if present:
            mapped[key] = next(iter(vals), "")
    if not mapped.get("platform") and platform:
        mapped["platform"] = platform
    if not mapped.get("platform") or not mapped.get("account_id"):
        raise ValueError("Missing platform or account_id; provide explicit platform or fix source")
    return mapped

def partition(accounts, notes=None, *, start=1, end=None, platform=None):
    ah, ar = read_table(accounts)
    end = len(ar) if end is None else end
    if start < 1 or end < start or end > len(ar):
        raise ValueError("Row range outside exported account records")
    all_keys, selected = set(), {}
    for row_no, raw in ar:
        row = normalize(ah, raw, platform)
        key = (row["platform"], row["account_id"])
        if key in all_keys:
            raise ValueError(f"Duplicate account identity at row {row_no}; reconcile account snapshots first")
        all_keys.add(key)
        if start <= row_no <= end:
            selected[key] = {"row": row_no, "account": row, "raw_account": raw, "notes": [], "duplicate_rows": [], "missing": []}
    outside = unmatched = missing_identity = 0
    if notes:
        nh, nr = read_table(notes)
        seen = {}
        for row_no, raw in nr:
            try:
                row = normalize(nh, raw, platform)
            except ValueError as e:
                if str(e).startswith("Missing platform"):
                    missing_identity += 1
                    continue
                raise
            key = (row["platform"], row["account_id"])
            if key not in all_keys:
                unmatched += 1
                continue
            if key not in selected:
                outside += 1
                continue
            post_id = row.get("post_id", "")
            # Missing ID: retain as unverified distinct record, never infer ID from title.
            if post_id:
                identity = (*key, post_id, row.get("observed_at", ""))
                if identity in seen:
                    if seen[identity] != raw:
                        raise ValueError(f"Conflicting content snapshot at note row {row_no}; reconcile")
                    selected[key]["duplicate_rows"].append(row_no)
                    continue
                seen[identity] = raw
            selected[key]["notes"].append({"source_row": row_no, "normalized": row, "raw": raw})
    manifests = []
    for group in selected.values():
        count = len(group["notes"])
        ready = sum(all(n["normalized"].get(k) for k in METRICS_KEYS) for n in group["notes"])
        group["note_count"] = count
        group["metric_identity_date_format_ready"] = ready
        group["status"] = "account_only" if not count else ("partial" if count != ready else "candidate_for_metrics")
        group["missing"] = [k for k in METRICS_KEYS if any(not n["normalized"].get(k) for n in group["notes"])] if count else ["content_rows"]
        manifests.append(group)
    return {"scope": {"start_row": start, "end_row": end}, "accounts": manifests,
            "unmatched_note_rows": unmatched, "outside_selected_note_rows": outside,
            "missing_identity_note_rows": missing_identity,
            "limitations": ["Only exact platform + account_id joins; case-sensitive identifiers.",
                            "Missing values preserved; candidate_for_metrics is not numeric validation.",
                            "Rows do not imply complete history. Original sources must remain private."]}

def write_batch(result, out):
    out = Path(out)
    # Never overwrite a previous run or source table.
    out.mkdir(parents=True, exist_ok=False)
    summary = dict(result)
    groups = summary["accounts"] = []
    for g in result["accounts"]:
        folder = out / f"row-{g['row']:04d}"
        folder.mkdir()
        (folder / "research_input.json").write_text(json.dumps(g, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        groups.append({k:v for k,v in g.items() if k not in ("notes","raw_account")})
        if g["notes"]:
            # Keep a candidate CSV, including blanks; do not claim it has valid exact numbers.
            cols = list(dict.fromkeys([*METRICS_KEYS, *(k for n in g["notes"] for k in n["normalized"])]))
            with (folder / "notes_candidate.csv").open("w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=cols)
                w.writeheader()
                w.writerows(n["normalized"] for n in g["notes"])
    (out/"manifest.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--accounts", required=True)
    p.add_argument("--notes")
    p.add_argument("--platform", help="Explicit platform for rows without a platform column")
    p.add_argument("--start-row", type=int, default=1)
    p.add_argument("--end-row", type=int)
    p.add_argument("--out", required=True, help="New directory; existing output is never overwritten")
    a=p.parse_args()
    try:
        result=partition(a.accounts,a.notes,start=a.start_row,end=a.end_row,platform=a.platform)
        write_batch(result,a.out)
        print("Prepared",len(result["accounts"]),"independent account inputs.")
    except (ValueError,OSError) as e:
        p.error(str(e))

if __name__=="__main__":
    main()
