#!/usr/bin/env python3
"""生成简体中文审阅表：按文件输出 enUS 与 zhCN 对照，并给出自动标记。

标记规则：
- latin：zhCN 出现 enUS 中不存在的拉丁词，疑似未译或残留
- ph：占位符集合不一致（%+d 与 %d 视为等价）
- num：阿拉伯数字或英/中数词归一后不一致
- color：ÿc 颜色码多重集不一致
- banned：命中禁用词
- short：enUS 行数比 zhCN 多 2 行以上，疑似漏行
"""
import argparse
import collections
import csv
import glob
import json
import os
import re

ROOT = "Eastern_Sun_Resurrected.mpq/data/local/lng/strings"
OUT = "i18n/reports"
FILES = [
    ("item-modifiers.json", "review-item-modifiers.csv"),
    ("skills.json", "review-skills.csv"),
    ("item-names.json", "review-item-names.csv"),
]
COLOR = re.compile(r"ÿc[0-9a-zA-Z;:@]")
PLACEHOLDER = re.compile(r"%[-+0-9.]*[dsif]|%%")
ESCAPE = re.compile(r"\\u[0-9a-fA-F]{4}")
LATIN = re.compile(r"[A-Za-z][A-Za-z'\-]{1,}")
BANNED = ("生命值", "魔法值", "光照半径", "攻击评级")

EN_NUMBERS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "twice": 2, "thrice": 3, "triple": 3, "tripled": 3,
    "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
    "eleven": 11, "twelve": 12, "twenty": 20, "thirty": 30, "forty": 40,
    "fifty": 50, "hundred": 100, "thousand": 1000, "million": 1000000,
}
CN_DIGITS = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
CN_UNITS = {"十": 10, "百": 100, "千": 1000, "万": 10000}
# 只认“第X”与“X+量词”结构，避免“统一”“十分”等词误报
# 序数与“X+量词”结构；因比较只取 enUS 缺少的数字，量词数字不会造成误报
CN_NUMBER_RE = re.compile(
    r"第([一二三四五六七八九十百千万]+)"
    r"|([一二三四五六七八九十百千万]+)(?=[个次倍层秒点支道名件颗种阶场周级米年月日幕条张片发段行项类位环把只座号])"
)
THOUSANDS = re.compile(r"^\d{1,3}(?:[.,]\d{3})+")


def cn_value(text):
    """把“十二”“二十”“一百”这类简单中文数字转为数值。"""
    total = 0
    digit = 0
    for ch in text:
        if ch in CN_DIGITS:
            digit = CN_DIGITS[ch]
        elif ch in CN_UNITS:
            unit = CN_UNITS[ch]
            total += (digit or 1) * unit
            digit = 0
    return total + digit


def numbers(text):
    """提取归一后的数字：阿拉伯数字（含千分位）、英文数词、中文数词。"""
    text = COLOR.sub("", text)  # 颜色码里的数字（ÿc9 的 9）不参与比较
    out = set()
    for token in re.findall(r"\d{1,3}(?:[.,]\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?", text):
        head = THOUSANDS.match(token)
        if head:
            # 10.000 / 1,000,000 属千分位，去掉分隔符；尾段若为小数则保留
            rest = token[len(head.group(0)):]
            token = re.sub(r"[.,]", "", head.group(0)) + rest
        out.add(token)
    for word, value in EN_NUMBERS.items():
        if re.search(r"\b" + word + r"\b", text, re.I):
            out.add(str(value))
    for match in CN_NUMBER_RE.finditer(text):
        out.add(str(cn_value(match.group(1) or match.group(2))))
    return out


def has_unit_abbrev(text):
    """含 k/million 或万/千缩写时，单位换算无法归一，跳过数字比较。"""
    return bool(re.search(r"\d\s*k\b|\d+\s*million|\d+\s*thousand", text, re.I) or re.search(r"\d\s*[万千]", text))


def placeholders(text):
    return collections.Counter(tok.replace("+", "") for tok in PLACEHOLDER.findall(text))


def latin_tokens(text):
    """按词根比较：连字符与撇号拆开，避免“Point-NM”整体吞掉“NM”。"""
    clean = ESCAPE.sub("", PLACEHOLDER.sub("", COLOR.sub("", text)))
    parts = set()
    for token in LATIN.findall(clean):
        for piece in re.split(r"[-']", token):
            if piece:
                parts.add(piece.lower())
    return parts


def flags(en, zh):
    found = []
    if latin_tokens(zh) - latin_tokens(en):
        found.append("latin")
    if placeholders(en) != placeholders(zh):
        found.append("ph")
    # 只报 enUS 有而 zhCN 缺的数字；中文量词多出的数字属自然表达
    if not (has_unit_abbrev(en) or has_unit_abbrev(zh)) and (numbers(en) - numbers(zh)):
        found.append("num")
    if collections.Counter(COLOR.findall(en)) != collections.Counter(COLOR.findall(zh)):
        found.append("color")
    if any(term in zh for term in BANNED):
        found.append("banned")
    if en.count("\n") - zh.count("\n") >= 2:
        found.append("short")
    return ",".join(found)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=ROOT)
    parser.add_argument("--out", default=OUT)
    args = parser.parse_args()

    for src, dst in FILES:
        path = os.path.join(args.root, src)
        if not os.path.exists(path):
            continue
        rows = []
        for entry in json.loads(open(path, encoding="utf-8-sig").read()):
            if not isinstance(entry, dict):
                continue
            en = (entry.get("enUS") or "").strip()
            zh = (entry.get("zhCN") or "").strip()
            if not en or not zh:
                continue
            rows.append({
                "file": src,
                "key": entry.get("Key"),
                "lines": en.count("\n") + 1,
                "flags": flags(en, zh),
                "enUS": en.replace("\n", "\\n"),
                "zhCN": zh.replace("\n", "\\n"),
            })
        # 有标记的排前面，便于逐条处理
        rows.sort(key=lambda row: (row["flags"] == "", row["key"]))
        os.makedirs(args.out, exist_ok=True)
        target = os.path.join(args.out, dst)
        with open(target, "w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.DictWriter(handle, fieldnames=["file", "key", "lines", "flags", "enUS", "zhCN"])
            writer.writeheader()
            writer.writerows(rows)
        counter = collections.Counter(
            name for row in rows for name in (row["flags"].split(",") if row["flags"] else [])
        )
        print(f"{src}: {len(rows)} 条，标记 {sum(1 for r in rows if r['flags'])} 条，{dict(counter)}")


if __name__ == "__main__":
    main()
