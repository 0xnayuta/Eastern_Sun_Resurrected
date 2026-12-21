#!/usr/bin/env python3
"""审计固定值文本中的 %%：不含格式化占位符却使用 %% 的条目会被游戏原样显示。

用法（在仓库根）：
    python tools/i18n_percent_audit.py

输出：i18n/reports/percent-audit.csv
列：file,key,lang,count,lines,sample
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DEFAULT_STRINGS = REPO / "Eastern_Sun_Resurrected.mpq" / "data" / "local" / "lng" / "strings"
# 与 i18n_check.py 保持一致：D2R 占位符（含 %0/%1 位置引用）
PLACEHOLDER = re.compile(r"%(?!%)(?:\d+\$)?[-+0#]*\d*(?:\.\d+)?[diouxXeEfFgGaAcspn]|%[0-9]+")
LANGS = ("enUS", "zhCN")


def main():
    ap = argparse.ArgumentParser(description="审计固定值文本中的 %%")
    ap.add_argument("--strings", default=str(DEFAULT_STRINGS))
    ap.add_argument("--out", default=str(REPO / "i18n" / "reports" / "percent-audit.csv"))
    args = ap.parse_args()

    rows = []
    for path in sorted(Path(args.strings).glob("*.json")):
        if path.name == "MANIFEST.json":
            continue
        data = json.loads(open(path, encoding="utf-8-sig").read())
        for e in data:
            for lang in LANGS:
                v = e.get(lang) or ""
                if "%%" in v and not PLACEHOLDER.search(v):
                    rows.append([path.name, e.get("Key", ""), lang, v.count("%%"),
                                 len(v.splitlines()), v[:60].replace("\n", "\\n")])

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["file", "key", "lang", "count", "lines", "sample"])
        w.writerows(rows)

    entries = len({(r[0], r[1]) for r in rows})
    print(f"条目 {entries} 个，行 {len(rows)} 条，%% 合计 {sum(r[3] for r in rows)}")
    return 1 if rows else 0


if __name__ == "__main__":
    sys.exit(main())
