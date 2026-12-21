#!/usr/bin/env python3
"""生成官方简体中文基线 与 ESR 现行简中 的对照台账。

用法（在仓库根）：
    python tools/i18n_report.py
    python tools/i18n_report.py --official i18n/official/3.4.95041 --out-dir i18n/reports

输出：
    i18n/reports/official-vs-esr.csv  全量映射
    i18n/reports/stats.csv            每文件统计

status 取值：
    same              两边 Key 与 enUS 相同，zhCN 相同
    translation_diff  两边 Key 与 enUS 相同，zhCN 不同
    enus_changed      两边 Key 相同，enUS 不同（mod 改动，官方文本不能直接套用）
    esr_only          仅 ESR 存在
    official_only     仅官方存在
"""
import argparse
import csv
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DEFAULT_OFFICIAL = REPO / "i18n" / "official" / "3.4.95041"
DEFAULT_ESR = REPO / "Eastern_Sun_Resurrected.mpq" / "data" / "local" / "lng" / "strings"
STATUSES = ("same", "translation_diff", "enus_changed", "esr_only", "official_only")


def load(path):
    """按 Key 建索引；重复 Key 后者覆盖，返回值同时给出重复数量。"""
    with open(path, encoding="utf-8-sig") as f:
        data = json.load(f)
    index, dups = {}, 0
    for e in data:
        if e["Key"] in index:
            dups += 1
        index[e["Key"]] = e
    return index, dups


def main():
    ap = argparse.ArgumentParser(description="生成官方简中 vs ESR 简中对照台账")
    ap.add_argument("--official", default=str(DEFAULT_OFFICIAL), help="官方基线目录")
    ap.add_argument("--esr", default=str(DEFAULT_ESR), help="ESR strings 目录")
    ap.add_argument("--out-dir", default=str(REPO / "i18n" / "reports"), help="输出目录")
    args = ap.parse_args()

    official_dir = Path(args.official)
    esr_dir = Path(args.esr)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    official_files = sorted(p.name for p in official_dir.glob("*.json") if p.name != "MANIFEST.json")
    if not official_files:
        sys.exit(f"官方基线目录为空：{official_dir}")

    rows, stats = [], []
    totals = {k: 0 for k in STATUSES}
    missing_in_esr = []
    for name in official_files:
        esr_path = esr_dir / name
        if not esr_path.exists():
            missing_in_esr.append(name)
            continue
        off, off_dups = load(official_dir / name)
        esr, esr_dups = load(esr_path)
        shared = off.keys() & esr.keys()
        counts = {k: 0 for k in STATUSES}
        for key in sorted(shared):
            o, e = off[key], esr[key]
            if o.get("enUS") != e.get("enUS"):
                status = "enus_changed"
            elif o.get("zhCN", "") == e.get("zhCN", ""):
                status = "same"
            else:
                status = "translation_diff"
            counts[status] += 1
            rows.append([name, key, status, o.get("enUS", ""), o.get("zhCN", ""), e.get("zhCN", "")])
        for key in sorted(esr.keys() - off.keys()):
            counts["esr_only"] += 1
            e = esr[key]
            rows.append([name, key, "esr_only", e.get("enUS", ""), "", e.get("zhCN", "")])
        for key in sorted(off.keys() - esr.keys()):
            counts["official_only"] += 1
            o = off[key]
            rows.append([name, key, "official_only", o.get("enUS", ""), o.get("zhCN", ""), ""])
        for k in STATUSES:
            totals[k] += counts[k]
        stats.append([name, len(off), len(esr), len(shared)] + [counts[k] for k in STATUSES] + [off_dups, esr_dups])

    with open(out_dir / "official-vs-esr.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["file", "key", "status", "enUS", "official_zhCN", "esr_zhCN"])
        w.writerows(rows)
    with open(out_dir / "stats.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["file", "official_entries", "esr_entries", "shared_keys"] + list(STATUSES) + ["official_dup_keys", "esr_dup_keys"])
        w.writerows(stats)

    if missing_in_esr:
        print(f"警告：ESR 缺少官方文件：{', '.join(missing_in_esr)}")
    print(f"官方文件 {len(stats)} 个，台账 {len(rows)} 行")
    for k in STATUSES:
        print(f"  {k}: {totals[k]}")


if __name__ == "__main__":
    main()
