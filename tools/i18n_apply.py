#!/usr/bin/env python3
"""按台账/清单批量替换 strings/*.json 的 zhCN，保留原文件编码、换行与缩进。

用法（在仓库根）：
    python tools/i18n_apply.py --changes i18n/reports/todo-batch1.csv --only-apply --dry-run
    python tools/i18n_apply.py --changes i18n/reports/todo-batch1.csv --only-apply
    python tools/i18n_apply.py --changes i18n/reports/manual-fix-batch1.csv --escape-newlines

清单列：
    todo-*.csv      file,key,action,enUS,official_zhCN,esr_zhCN
    manual-*.csv    file,key,enUS,zhCN
"""
import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
STRINGS = REPO / "Eastern_Sun_Resurrected.mpq" / "data" / "local" / "lng" / "strings"
BOM = b"\xef\xbb\xbf"
KEY_RE = re.compile(r'^(\s*)"Key":\s*"((?:[^"\\]|\\.)*)"')
ZH_RE = re.compile(r'^(\s*)"zhCN":\s*"((?:[^"\\]|\\.)*)"(,?)(\r?\n)?$')


def load_changes(path, only_apply, escape_newlines):
    changes = defaultdict(dict)
    with open(path, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if only_apply:
                if r.get("action") != "apply_official":
                    continue
                value = r.get("official_zhCN") or ""
            else:
                value = r.get("zhCN") or ""
            if not value.strip():
                continue
            if escape_newlines:
                value = value.replace("\\n", "\n")
            changes[r["file"]][r["key"]] = value
    return changes


def apply_file(path, mapping, dry_run):
    raw = path.read_bytes()
    has_bom = raw.startswith(BOM)
    text = raw.decode("utf-8-sig")
    lines = text.splitlines(keepends=True)
    current, replaced = None, 0
    for i, line in enumerate(lines):
        km = KEY_RE.match(line)
        if km:
            current = json.loads('"' + km.group(2) + '"')
            continue
        if current not in mapping:
            continue
        zm = ZH_RE.match(line)
        if not zm:
            continue
        indent, _old, comma, nl = zm.groups()
        escaped = json.dumps(mapping[current], ensure_ascii=False)[1:-1]
        lines[i] = f'{indent}"zhCN": "{escaped}"{comma}{nl or ""}'
        replaced += 1
    out = (BOM if has_bom else b"") + "".join(lines).encode("utf-8")
    if not dry_run:
        path.write_bytes(out)
    return replaced


def verify(path, mapping):
    data = json.loads(open(path, encoding="utf-8-sig").read())
    actual = defaultdict(list)
    for e in data:
        if e.get("Key") in mapping:
            actual[e["Key"]].append(e.get("zhCN"))
    problems = []
    for key, expected in mapping.items():
        values = actual.get(key, [])
        if not values:
            problems.append((key, "key 不存在"))
        elif any(v != expected for v in values):
            problems.append((key, f"值不符：{values[:2]}"))
    return problems


def main():
    ap = argparse.ArgumentParser(description="批量替换 zhCN")
    ap.add_argument("--changes", action="append", required=True, help="清单 CSV，可重复")
    ap.add_argument("--only-apply", action="store_true", help="只处理 action=apply_official")
    ap.add_argument("--escape-newlines", action="store_true", help="把清单中的字面 \\n 转为换行")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    merged = defaultdict(dict)
    for path in args.changes:
        for file, mapping in load_changes(path, args.only_apply, args.escape_newlines).items():
            merged[file].update(mapping)

    failed = False
    for file, mapping in sorted(merged.items()):
        path = STRINGS / file
        if not path.exists():
            print(f"跳过（不存在）：{file}")
            failed = True
            continue
        n = apply_file(path, mapping, args.dry_run)
        problems = verify(path, mapping) if not args.dry_run else []
        status = "dry-run" if args.dry_run else "已写"
        print(f"{status} {file}: 期望 {len(mapping)} 条，替换 {n} 行，问题 {len(problems)}")
        for key, why in problems[:10]:
            print(f"  ! {key}: {why}")
        if problems:
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
