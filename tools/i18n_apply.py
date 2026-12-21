#!/usr/bin/env python3
"""按台账/清单批量替换 strings/*.json 的指定语言字段，保留编码、换行与缩进。

用法（在仓库根）：
    python tools/i18n_apply.py --changes i18n/reports/todo-batch1.csv --only-apply --dry-run
    python tools/i18n_apply.py --changes i18n/reports/todo-batch1.csv --only-apply
    python tools/i18n_apply.py --changes i18n/reports/manual-fix-percent.csv --field enUS,zhCN
    python tools/i18n_apply.py --changes i18n/reports/manual-fix-skills.csv --escape-newlines

清单格式：
    todo-*.csv      file,key,action,enUS,official_zhCN,esr_zhCN   仅 zhCN、仅 apply_official
    manual-*.csv    file,key,zhCN                                仅 zhCN
    多字段清单      file,key,field,value                         field 为 enUS / zhCN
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
FIELD_RE = {
    f: re.compile(r'^(\s*)"%s":\s*"((?:[^"\\]|\\.)*)"(,?)(\r?\n)?$' % f)
    for f in ("enUS", "zhCN", "zhTW")
}


def load_changes(path, only_apply, escape_newlines, fields):
    """返回 {file: {key: {field: value}}}。"""
    changes = defaultdict(lambda: defaultdict(dict))
    with open(path, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if only_apply:
                if r.get("action") != "apply_official":
                    continue
                field = "zhCN"
                value = r.get("official_zhCN") or ""
            else:
                field = (r.get("field") or "zhCN").strip()
                value = r.get("value")
                if value is None:
                    value = r.get(field) or r.get("zhCN") or ""
            if field not in fields:
                continue
            if not value.strip():
                continue
            if escape_newlines:
                value = value.replace("\\n", "\n")
            changes[r["file"]][r["key"]][field] = value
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
        fields = mapping.get(current)
        if not fields:
            continue
        for field, value in fields.items():
            zm = FIELD_RE[field].match(line)
            if not zm:
                continue
            indent, _old, comma, nl = zm.groups()
            escaped = json.dumps(value, ensure_ascii=False)[1:-1]
            lines[i] = f'{indent}"{field}": "{escaped}"{comma}{nl or ""}'
            replaced += 1
            break
    out = (BOM if has_bom else b"") + "".join(lines).encode("utf-8")
    if not dry_run:
        path.write_bytes(out)
    return replaced


def verify(path, mapping):
    data = json.loads(open(path, encoding="utf-8-sig").read())
    index = defaultdict(list)
    for e in data:
        index[e.get("Key")].append(e)
    problems = []
    for key, fields in mapping.items():
        entries = index.get(key, [])
        if not entries:
            problems.append((key, "key 不存在"))
            continue
        for field, expected in fields.items():
            if any(e.get(field) != expected for e in entries):
                problems.append((key, f"{field} 值不符：{[e.get(field) for e in entries][:2]}"))
    return problems


def main():
    ap = argparse.ArgumentParser(description="批量替换指定语言字段")
    ap.add_argument("--changes", action="append", required=True, help="清单 CSV，可重复")
    ap.add_argument("--only-apply", action="store_true", help="只处理 action=apply_official")
    ap.add_argument("--field", default="zhCN", help="逗号分隔的字段，默认 zhCN")
    ap.add_argument("--escape-newlines", action="store_true", help="把清单中的字面 \\n 转为换行")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    fields = {f.strip() for f in args.field.split(",") if f.strip()}
    unknown = fields - set(FIELD_RE)
    if unknown:
        sys.exit(f"不支持的字段：{''.join(unknown)}")

    merged = defaultdict(lambda: defaultdict(dict))
    for path in args.changes:
        for file, keys in load_changes(path, args.only_apply, args.escape_newlines, fields).items():
            for key, values in keys.items():
                merged[file][key].update(values)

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
