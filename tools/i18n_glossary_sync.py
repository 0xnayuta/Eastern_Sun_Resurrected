#!/usr/bin/env python3
"""用当前 ESR 字符串刷新 glossary.csv 的 esr_zhCN、match 与 decision。

用法（在仓库根）：
    python tools/i18n_glossary_sync.py --dry-run
    python tools/i18n_glossary_sync.py --apply

decision 取值：
    official     已采用官方简中（match=SAME）
    esr          有意保留 ESR 现值（DIFF 且有 override 依据）
    retranslate  mod 新增或改名，按术语表自译
    pending      待决策（DIFF 且无结论）
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
STRINGS = REPO / "Eastern_Sun_Resurrected.mpq" / "data" / "local" / "lng" / "strings"
GLOSSARY = REPO / "i18n" / "glossary.csv"
OVERRIDES = REPO / "i18n" / "overrides.csv"
FIELDS = ["key", "enUS", "official_zhCN", "esr_zhCN", "match", "decision", "status", "note"]


def norm(s):
    return re.sub(r"[\s:：，,。.！!？?、（）()\-%]", "", s or "")


def current_values():
    out = {}
    for path in sorted(STRINGS.glob("*.json")):
        if path.name == "MANIFEST.json":
            continue
        for e in json.loads(open(path, encoding="utf-8-sig").read()):
            if isinstance(e, dict) and e.get("Key"):
                out[e["Key"]] = (e.get("zhCN") or "", e.get("enUS") or "")
    return out


def load_overrides():
    keys = set()
    if OVERRIDES.exists():
        with open(OVERRIDES, encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if r.get("key"):
                    keys.add(r["key"])
    return keys


def main():
    ap = argparse.ArgumentParser(description="刷新 glossary 的当前值与决策")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--glossary", default=str(GLOSSARY))
    args = ap.parse_args()

    rows = list(csv.DictReader(open(args.glossary, encoding="utf-8-sig")))
    cur = current_values()
    ov = load_overrides()
    changed = same = missing = 0
    for r in rows:
        key = r["key"]
        if key not in cur:
            missing += 1
            r["decision"] = "pending"
            continue
        ez, ee = cur[key]
        old = r.get("esr_zhCN", "")
        r["esr_zhCN"] = ez
        r["match"] = "SAME" if norm(r.get("official_zhCN", "")) == norm(ez) else "DIFF"
        note = r.get("note", "")
        if r["match"] == "SAME":
            r["decision"] = "official"
            same += 1
        elif "mod 新增" in note or "mod 改名" in note:
            r["decision"] = "retranslate"
        elif key in ov:
            r["decision"] = "esr"
        else:
            r["decision"] = "pending"
        if old != ez:
            changed += 1
            print(f"更新 {key}: {old[:24]!r} → {ez[:24]!r} ({r['match']}, {r['decision']})")
    print(f"共 {len(rows)} 条：值变更 {changed}，SAME {same}，ESR 缺失 {missing}")
    if args.apply:
        with open(args.glossary, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            w.writeheader()
            w.writerows(rows)
        print("已写入", args.glossary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
