#!/usr/bin/env python3
"""按 glossary.csv 的作用域校验简体中文术语一致性。

scope 取值：
- key   只校验 glossary.key 指定的条目（UI 标签、物品名）
- stat  只校验属性类条目（ModStr/ItemStats/Itemmod 等前缀）
- skill 只校验 skills.json
- all   全库校验（用于无同形冲突的术语）

比较时把全角冒号、括号、空格归一，避免把标点规范误报为术语违规。
"""
import argparse
import collections
import csv
import glob
import json
import os
import re

ROOT = "Eastern_Sun_Resurrected.mpq/data/local/lng/strings"
OUT = "i18n/reports/term-violations.csv"
STAT_PREFIX = ("ModStr", "Moditem", "ItemStats", "strMod", "PoisLen", "ModStre", "Modstr")


PLACEHOLDER = re.compile(r"%[-+0-9.]*[dsif]|%%|ÿc[0-9a-zA-Z;:@]|\\u[0-9a-fA-F]{4}")
CJK = re.compile(r"[\u4e00-\u9fff]+")


def norm(text):
    """只保留中文字符，避免占位符、颜色码与标点差异干扰比较。"""
    return "".join(CJK.findall(text))


def in_scope(scope, glossary_key, filename, entry):
    key = entry.get("Key") or ""
    if scope == "key":
        return key == glossary_key
    if scope == "stat":
        return key.startswith(STAT_PREFIX)
    if scope == "skill":
        return filename == "skills.json"
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=ROOT)
    parser.add_argument("--glossary", default="i18n/glossary.csv")
    parser.add_argument("--out", default=OUT)
    args = parser.parse_args()

    terms = list(csv.DictReader(open(args.glossary, encoding="utf-8-sig")))
    ignore = set()
    if os.path.exists("i18n/term-ignore.csv"):
        for row in csv.DictReader(open("i18n/term-ignore.csv", encoding="utf-8-sig")):
            ignore.add((row["term_en"], row["file"], row["key"]))
    rows = []
    for term in terms:
        en = term["enUS"].strip()
        zh = term["official_zhCN"].strip()
        scope = term.get("scope") or "all"
        if len(en) < 4 or len(zh) < 2 or en == "Level" or term["decision"] in ("esr", "retranslate"):
            continue
        pattern = re.compile(r"(?<![A-Za-z])" + re.escape(en) + r"(?![A-Za-z])", re.I)
        for path in glob.glob(os.path.join(args.root, "*.json")):
            name = os.path.basename(path)
            if name == "MANIFEST.json":
                continue
            for entry in json.loads(open(path, encoding="utf-8-sig").read()):
                if not isinstance(entry, dict) or not in_scope(scope, term["key"], name, entry):
                    continue
                src = entry.get("enUS") or ""
                dst = entry.get("zhCN") or ""
                if not src.strip() or not dst.strip() or not pattern.search(src):
                    continue
                if (en, name, entry.get("Key")) in ignore:
                    continue
                core = norm(zh)
                if not core:
                    continue
                if core not in norm(dst):
                    rows.append({
                        "term_en": en,
                        "official_zh": zh,
                        "scope": scope,
                        "file": name,
                        "key": entry.get("Key"),
                        "zhCN": dst,
                    })

    out_parent = os.path.dirname(args.out)
    if out_parent:
        os.makedirs(out_parent, exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=["term_en", "official_zh", "scope", "file", "key", "zhCN"])
        writer.writeheader()
        writer.writerows(rows)

    counter = collections.Counter((row["term_en"], row["official_zh"]) for row in rows)
    print(f"违规 {len(rows)} 条，{len(counter)} 组")
    for (en, zh), count in counter.most_common(20):
        print(f"  {count:3}  {en} → {zh}")


if __name__ == "__main__":
    main()
