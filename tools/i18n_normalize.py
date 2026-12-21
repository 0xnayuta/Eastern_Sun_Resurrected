#!/usr/bin/env python3
"""按统一规范规范化 strings/*.json 的 zhCN：标点全角、中英数间空格、术语。

用法（在仓库根）：
    python tools/i18n_normalize.py --rule punctuation --dry-run
    python tools/i18n_normalize.py --rule punctuation --apply
    python tools/i18n_normalize.py --rule spacing,terms --apply
    python tools/i18n_normalize.py --rule terms4 --apply

规则：
    punctuation  半角冒号/逗号/问号/括号/句点改全角，省略号改……
    spacing      数字、英文、占位符与中文之间加空格；数字与 % 之间不加
    terms        N3 术语批量（机率、生命值、冰冷抗性 等）
    terms4       N4 新创词统一（符徽、猛槌、野性狂暴 等）

排除：颜色码 ÿcX、URL、%0/%1 格式串、R.I.P.、小数、keybinds.json。
写入方式为行级替换，保留 BOM、换行与缩进；私用区字符保持 \\uXXXX 转义。
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
STRINGS = REPO / "Eastern_Sun_Resurrected.mpq" / "data" / "local" / "lng" / "strings"
BOM = b"\xef\xbb\xbf"
CJK = "\u4e00-\u9fff"
PUA = "\ue000-\uf8ff"
PH = r"%(?:\d+\$)?[-+0#]*\d*(?:\.\d+)?[dsifxX]"
KEY_RE = re.compile(r'^(\s*)"Key":\s*"((?:[^"\\]|\\.)*)"')
ZH_RE = re.compile(r'^(\s*)"zhCN":\s*"((?:[^"\\]|\\.)*)"(,?)(\r?\n)?$')

PROTECT = [
    re.compile(r"ÿc[0-9a-zA-Z;:@]"),
    re.compile(r"https?://[^\s\n]+"),
    re.compile(r"<[^>\n]*>"),  # D2 文本标记，如 <STAR>
    re.compile(r"%\d"),
    re.compile(r"R\.I\.P\."),
]

# UI 拼接标记，不是句子，跳过规范化
SKIP_KEYS = {"ConcatenatedStringEnding"}

# N3：官方术语与批量修正：(旧, 新, 仅这些文件, 排除这些文件)
TERM_N3 = [
    ("最大生命值", "生命最大值"),
    ("生命值", "生命"),
    ("冰冷", "冰霜"),
    ("集气", "充能"),
    ("魔像", "傀儡", None, {"item-names.json"}),
    ("著", "着"),
    ("雷电", "闪电", None, {"item-names.json"}),
    ("灵气", "光环", None, {"item-names.json"}),
    ("圣坛", "魔坛"),
    ("准确率", "命中值"),
    ("魔法值", "法力"),
    ("机率", "几率"),
]

# N4：ESR 新创词统一
TERM_N4 = [
    ("符印", "符徽"),
    ("槌击敌人", "猛击敌人", {"skills.json"}, None),
    ("和槌击各自", "和猛槌各自", {"skills.json"}, None),
    ("野性怒火", "野性狂暴"),
    ("异能法珠", "怪异法珠"),
    ("体能与能量", "软性体能与软性能量", {"item-modifiers.json"}, None),
    ("提高最大生命与法力", "提高生命最大值与法力最大值", {"item-modifiers.json"}, None),
]


def protect(text):
    store = []

    def sub(m):
        store.append(m.group(0))
        return chr(0xF000 + len(store) - 1)

    for rx in PROTECT:
        text = rx.sub(sub, text)
    return text, store


def restore(text, store):
    for i, s in enumerate(store):
        text = text.replace(chr(0xF000 + i), s)
    return text


def fix_punctuation(text):
    text = re.sub(r":[ \t]*", "：", text)
    text = re.sub(r",[ \t]*", "，", text)
    text = re.sub(r"(?<!/)\?", "？", text)
    text = re.sub(r"[ \t]*\(", "（", text)
    text = re.sub(r"\)[ \t]*", "）", text)
    text = re.sub(r"\.{2,}", "……", text)
    text = re.sub(r"\.(?=(?:[" + PUA + r"])*\s*(?:\n|$|[" + CJK + r"]))", "。", text)
    return text


def fix_spacing(text):
    text = re.sub(r"(\d)([" + CJK + r"])", r"\1 \2", text)
    text = re.sub(r"([" + CJK + r"])((?:(?:[" + PUA + r"])+)?\d)", r"\1 \2", text)
    text = re.sub(r"%([" + CJK + r"])", r"% \1", text)
    text = re.sub(r"(" + PH + r")([" + CJK + r"])", r"\1 \2", text)
    text = re.sub(r"([" + CJK + r"])(" + PH + r")", r"\1 \2", text)
    text = re.sub(r"(%\d)([" + CJK + r"])", r"\1 \2", text)
    text = re.sub(r"([" + CJK + r"])(%\d)", r"\1 \2", text)
    text = re.sub(r"([A-Za-z])([" + CJK + r"])", r"\1 \2", text)
    text = re.sub(r"([" + CJK + r"])([A-Za-z])", r"\1 \2", text)
    return text


# 官方保留“冰冷”的固定说法：地名、怪物名、Cold Length
GUARDS = ["冰冷之原", "冰冷乌鸦", "冰冷时间"]


def apply_terms(text, rules, file_name):
    store = []
    for g in GUARDS:
        if g in text:
            store.append(g)
            text = text.replace(g, chr(0xF400 + len(store) - 1))
    for rule in rules:
        old, new = rule[0], rule[1]
        allow = rule[2] if len(rule) > 2 else None
        deny = rule[3] if len(rule) > 3 else None
        if allow is not None and file_name not in allow:
            continue
        if deny is not None and file_name in deny:
            continue
        if old == "著":
            text = re.sub(r"(?<!显)著", "着", text)
            continue
        text = text.replace(old, new)
    for i, g in enumerate(store):
        text = text.replace(chr(0xF400 + i), g)
    return text


def normalize(text, rules, file_name):
    if "terms" in rules:
        text = apply_terms(text, TERM_N3, file_name)
    if "terms4" in rules:
        text = apply_terms(text, TERM_N4, file_name)
    if "spacing" in rules:
        # 位置占位符 %0/%1 会被 PROTECT 保护，需在保护前处理
        text = re.sub(r"(%\d)([" + CJK + r"])", r"\1 \2", text)
        text = re.sub(r"([" + CJK + r"])(%\d)", r"\1 \2", text)
    if "punctuation" in rules or "spacing" in rules:
        protected, store = protect(text)
        # 含 %0/%1 位置引用的文本是格式化串，不按句子处理标点
        if "punctuation" in rules and not re.search(r"%\d", text):
            protected = fix_punctuation(protected)
        if "spacing" in rules:
            protected = fix_spacing(protected)
        text = restore(protected, store)
    return text


def escape_value(value):
    s = json.dumps(value, ensure_ascii=False)[1:-1]
    return re.sub(r"[\ue000-\uf8ff]", lambda m: "\\u%04X" % ord(m.group(0)), s)


def process_file(path, rules, apply):
    raw = path.read_bytes()
    has_bom = raw.startswith(BOM)
    lines = raw.decode("utf-8-sig").splitlines(keepends=True)
    current, rows, changed = None, [], False
    for i, line in enumerate(lines):
        km = KEY_RE.match(line)
        if km:
            current = json.loads('"' + km.group(2) + '"')
            continue
        zm = ZH_RE.match(line)
        if not zm:
            continue
        indent, escaped, comma, nl = zm.groups()
        if current in SKIP_KEYS:
            continue
        old = json.loads('"' + escaped + '"')
        if not old:
            continue
        new = normalize(old, rules, path.name)
        if new == old:
            continue
        rows.append([path.name, current, old, new])
        if apply:
            lines[i] = f'{indent}"zhCN": "{escape_value(new)}"{comma}{nl or ""}'
            changed = True
    if apply and changed:
        path.write_bytes((BOM if has_bom else b"") + "".join(lines).encode("utf-8"))
    return rows


def main():
    ap = argparse.ArgumentParser(description="按统一规范规范化 zhCN")
    ap.add_argument("--rule", required=True, help="punctuation,spacing,terms,terms4 逗号分隔")
    ap.add_argument("--strings", default=str(STRINGS))
    ap.add_argument("--preview", default=str(REPO / "i18n" / "reports" / "normalize-preview.csv"))
    ap.add_argument("--apply", action="store_true", help="写入文件；缺省只预览")
    ap.add_argument("--limit", type=int, default=30, help="预览打印条数")
    args = ap.parse_args()

    rules = {r.strip() for r in args.rule.split(",") if r.strip()}
    unknown = rules - {"punctuation", "spacing", "terms", "terms4"}
    if unknown:
        sys.exit(f"未知规则：{','.join(unknown)}")

    rows = []
    for path in sorted(Path(args.strings).glob("*.json")):
        if path.name in ("MANIFEST.json", "keybinds.json"):
            continue
        rows.extend(process_file(path, rules, args.apply))

    out = Path(args.preview)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["file", "key", "before", "after"])
        w.writerows(rows)

    print(f"规则 {','.join(sorted(rules))}：变更条目 {len(rows)} 个")
    for r in rows[: args.limit]:
        print(f"--- {r[0]} {r[1]}")
        print(f"  前: {r[2][:140]!r}")
        print(f"  后: {r[3][:140]!r}")
    print(f"预览已写入 {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
