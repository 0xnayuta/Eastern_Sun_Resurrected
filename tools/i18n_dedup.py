#!/usr/bin/env python3
"""删除 strings/*.json 中内容完全相同的重复 Key，保留首条。

用法（在仓库根）：
    python tools/i18n_dedup.py --dry-run
    python tools/i18n_dedup.py --apply

仅处理内容完全相同的重复（enUS 与 zhCN 均一致）；内容不同的重复只报告，不删除。
行级删除，保留 BOM、换行与缩进。
"""
import argparse
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
STRINGS = REPO / "Eastern_Sun_Resurrected.mpq" / "data" / "local" / "lng" / "strings"
BOM = b"\xef\xbb\xbf"


def braces(line):
    """返回行内不在字符串中的花括号。"""
    out, in_str, esc = [], False, False
    for ch in line:
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        else:
            if ch == '"':
                in_str = True
            elif ch in "{}":
                out.append(ch)
    return "".join(out)


def element_spans(lines):
    """返回数组元素的行范围 [(start, end)]，end 含结尾 } 行。"""
    spans, depth, start = [], 0, None
    for i, line in enumerate(lines):
        b = braces(line)
        for ch in b:
            depth += 1 if ch == "{" else -1
            if ch == "{" and depth == 1:
                start = i
            elif ch == "}" and depth == 0 and start is not None:
                spans.append((start, i))
                start = None
    return spans


def process(path, apply):
    raw = path.read_bytes()
    has_bom = raw.startswith(BOM)
    lines = raw.decode("utf-8-sig").splitlines(keepends=True)
    data = json.loads(raw.decode("utf-8-sig"))
    counts = Counter(e.get("Key") for e in data if isinstance(e, dict))
    dups = {k: v for k, v in counts.items() if v > 1}
    if not dups:
        return [], []
    by_key = defaultdict(list)
    for i, e in enumerate(data):
        if isinstance(e, dict):
            by_key[e.get("Key")].append((i, e))
    spans = element_spans(lines)
    if len(spans) != len(data):
        print(f"  ! {path.name}: 行级元素数 {len(spans)} 与 JSON 条目数 {len(data)} 不一致，跳过")
        return [], list(dups)
    same, diff = [], []
    for key, entries in by_key.items():
        if len(entries) < 2:
            continue
        sig = {(e.get("enUS"), e.get("zhCN")) for _, e in entries}
        if len(sig) == 1:
            same.append((key, [i for i, _ in entries]))
        else:
            diff.append(key)
    if apply and same:
        drop = set()
        for key, idxs in same:
            drop.update(idxs[1:])  # 保留首条
        keep = [l for n, l in enumerate(lines) if not any(s <= n <= e for s, e in (spans[i] for i in drop))]
        path.write_bytes((has_bom and BOM or b"") + "".join(keep).encode("utf-8"))
    return same, diff


def drop_by_id(path, ids, apply):
    """按 id 删除指定条目，保留数组首条规则之外的显式删除。"""
    raw = path.read_bytes()
    has_bom = raw.startswith(BOM)
    lines = raw.decode("utf-8-sig").splitlines(keepends=True)
    data = json.loads(raw.decode("utf-8-sig"))
    spans = element_spans(lines)
    if len(spans) != len(data):
        print(f"  ! {path.name}: 行级元素数 {len(spans)} 与 JSON 条目数 {len(data)} 不一致，跳过")
        return 0
    drop = [i for i, e in enumerate(data) if isinstance(e, dict) and e.get("id") in ids]
    if not drop:
        return 0
    if apply:
        keep = [l for n, l in enumerate(lines)
                if not any(spans[i][0] <= n <= spans[i][1] for i in drop)]
        path.write_bytes((has_bom and BOM or b"") + "".join(keep).encode("utf-8"))
    for i in drop:
        e = data[i]
        print(f"{'删除' if apply else '可删'} {path.name} id {e.get('id')} {e.get('Key')}")
    return len(drop)


def main():
    ap = argparse.ArgumentParser(description="删除重复 Key 或指定 id 的条目")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--strings", default=str(STRINGS))
    ap.add_argument("--file", help="仅处理该文件，配合 --drop-id")
    ap.add_argument("--drop-id", type=int, action="append", default=[], help="按 id 删除，可重复")
    args = ap.parse_args()

    if args.drop_id:
        if not args.file:
            sys.exit("--drop-id 需要同时指定 --file")
        drop_by_id(Path(args.strings) / args.file, set(args.drop_id), args.apply)
        return 0

    total_same = 0
    for path in sorted(Path(args.strings).glob("*.json")):
        if path.name == "MANIFEST.json":
            continue
        same, diff = process(path, args.apply)
        for key, idxs in same:
            total_same += 1
            print(f"{'删除' if args.apply else '可删'} {path.name} {key} x{len(idxs)}")
        for key in diff:
            print(f"保留 {path.name} {key}：内容不同，需人工确认")
    print(f"相同内容重复 {total_same} 组")
    return 0


if __name__ == "__main__":
    sys.exit(main())
