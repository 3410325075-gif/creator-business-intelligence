#!/usr/bin/env python3
"""Release checks; all fixtures are synthetic, created in a temporary directory."""
import csv
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "creator-business-intelligence"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SKILL / "scripts"))
import prepare_batch
import content_metrics

def csv_write(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(rows)

def main():
    manifest = json.loads((ROOT/"plugin.json").read_text())
    assert manifest["name"] == SKILL.name and manifest["version"] == "1.2.0"
    s=(SKILL/"SKILL.md").read_text()
    assert re.match(r"^---\nname: creator-business-intelligence\ndescription: .+\n---\n",s)
    for f in re.findall(r"\]\((references/[^)]+)\)",s):
        assert (SKILL/f).is_file(), f
    assert "V1.2" in s
    for f in SKILL.rglob("*"):
        assert not f.is_symlink()
        if f.is_file():
            assert f.suffix in {".md", ".py", ".yaml"}, f
    content_metrics.self_test()
    with tempfile.TemporaryDirectory() as temp:
        t=Path(temp)
        a=t/"accounts.csv"; n=t/"notes.csv"
        csv_write(a,[["博主ID","博主昵称","平台","粉丝数","获赞与收藏"],["001","同名","demo-a","100","450"],["002","同名","demo-a","200","800"],["001","同名","demo-b","300","900"]])
        header=["博主ID","平台","笔记ID","采集时间","发布时间","内容形式","点赞数","收藏数"]
        row=["001","demo-a","p1","2026-01-05","2026-01-01","video","20","5"]
        zero=["001","demo-a","p2","2026-01-05","2026-01-02","video","0",""]
        other=["001","demo-b","p1","2026-01-05","2026-01-01","video","99","1"]
        csv_write(n,[header,row,row,zero,other,["777","demo-a","p9","","","","",""],["","demo-a","p0","","","","",""]])
        result=prepare_batch.partition(a,n,start=1,end=2)
        assert [x["note_count"] for x in result["accounts"]]==[2,0]
        assert [x["status"] for x in result["accounts"]]==["candidate_for_metrics","account_only"]
        assert result["accounts"][0]["duplicate_rows"]==[2]
        assert result["outside_selected_note_rows"]==1 and result["unmatched_note_rows"]==1 and result["missing_identity_note_rows"]==1
        out=t/"private-batch"; prepare_batch.write_batch(result,out)
        m=json.loads((out/"manifest.json").read_text())
        assert m["accounts"][0]["account"]["account_id"]=="001" and not (out/"row-0002"/"notes_candidate.csv").exists()
        with (out/"row-0001"/"notes_candidate.csv").open() as f:
            metrics=content_metrics.analyze(csv.DictReader(f))
        g=metrics["groups"][0]
        assert g["summary"]["likes"]["median"]==10 and g["summary"]["saves"]["valid_n"]==1
        assert g["rows"][0]["ratios"]["saves_per_like"]==0.25
        assert g["rows"][1]["ratios"]["saves_per_like"] is None
        try: prepare_batch.write_batch(result,out)
        except FileExistsError: pass
        else: raise AssertionError("Existing output overwritten")
        # Conflicting duplicate snapshots are not silently discarded.
        csv_write(n,[header,row,[*row[:-1],"6"]])
        try: prepare_batch.partition(a,n)
        except ValueError as e: assert "Conflicting content snapshot" in str(e)
        else: raise AssertionError("Conflict accepted")
        # Missing timestamp preserves evidence but blocks candidate-ready status.
        csv_write(n,[header,["001","demo-a","p3","","","video","12",""]])
        assert prepare_batch.partition(a,n)["accounts"][0]["status"]=="partial"
        # Account-only use and range validation.
        assert prepare_batch.partition(a,start=3,end=3)["accounts"][0]["status"]=="account_only"
        try: prepare_batch.partition(a,start=1,end=4)
        except ValueError: pass
        else: raise AssertionError("Invalid range accepted")
        # Unknown platform must be provided explicitly.
        single=t/"single.csv"; csv_write(single,[["博主ID","博主昵称"],["007","demo"]])
        assert prepare_batch.partition(single,platform="demo-a")["accounts"][0]["account"]["account_id"]=="007"
    print("Release tests passed: stable IDs, cross-platform separation, dedup, conflicting snapshots, zero/missing, row range, account-only, outputs, package references.")

if __name__=="__main__":
    main()
