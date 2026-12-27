#!/usr/bin/env python3
"""审计数据表引用的字符串 Key 是否存在。

用途：检查 Eastern_Sun_Resurrected.mpq/data/global/excel/*.txt 中的
显示文本字段是否在 strings/*.json 中有对应 Key，并区分：
  - missing        ESR 与官方基线均无该 Key（上游遗留/自定义内容缺口）
  - official_only  官方基线存在该 Key，但 ESR strings 未包含

用法（在仓库根）：
    python tools/i18n_data_audit.py
    python tools/i18n_data_audit.py --out-dir i18n/reports --fail-on-missing

输出：
    i18n/reports/data-audit.csv

注意：cubemain.txt 的 description、gems.txt 的 name 等列为编辑器/内部说明，
不是本地化 Key，不纳入审计；sets.txt 使用 name（显示 Key），不使用 index。
"""
import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DEFAULT_ESR = REPO / "Eastern_Sun_Resurrected.mpq" / "data" / "local" / "lng" / "strings"
DEFAULT_OFFICIAL = REPO / "i18n" / "official" / "3.4.95041"
DEFAULT_DATA = REPO / "Eastern_Sun_Resurrected.mpq" / "data" / "global" / "excel"

# 每项：数据表、显示文本字段、行标识列、输出上下文列。
# 只列经过确认的字符串 Key 字段；注释列（*开头）和内部说明列不列入。
SPECS = [
    {"file": "misc.txt", "fields": ["namestr", "spelldescstr", "spelldescstr2"],
     "id": ["code"], "context": ["name", "spawnable", "type"]},
    {"file": "armor.txt", "fields": ["namestr", "spelldescstr", "spelldescstr2"],
     "id": ["code"], "context": ["name", "spawnable", "type"]},
    {"file": "weapons.txt", "fields": ["namestr", "spelldescstr", "spelldescstr2"],
     "id": ["code"], "context": ["name", "spawnable", "type"]},
    {"file": "uniqueitems.txt", "fields": ["index"],
     "id": ["index"], "context": ["disabled", "spawnable", "lvl", "code", "*ItemName"]},
    {"file": "setitems.txt", "fields": ["index"],
     "id": ["index"], "context": ["set", "disabled", "spawnable", "item"]},
    {"file": "sets.txt", "fields": ["name"],
     "id": ["index"], "context": []},
    {"file": "monstats.txt", "fields": ["NameStr", "DescStr"],
     "id": ["Id"], "context": ["enabled", "NameStr"]},
    {"file": "levels.txt", "fields": ["LevelName"],
     "id": ["Id"], "context": ["Name"]},
    {"file": "itemstatcost.txt",
     "fields": ["descstrpos", "descstrneg", "descstr2", "dgrpstrpos", "dgrpstrneg", "dgrpstr2"],
     "id": ["Stat"], "context": ["descfunc", "descstrpos", "descstrneg"]},
    {"file": "magicprefix.txt", "fields": ["Name"],
     "id": ["Name"], "context": ["spawnable", "level"]},
    {"file": "magicsuffix.txt", "fields": ["Name"],
     "id": ["Name"], "context": ["spawnable", "level"]},
    {"file": "automagic.txt", "fields": ["Name"],
     "id": ["Name"], "context": ["spawnable", "level"]},
    {"file": "runes.txt", "fields": ["Name"],
     "id": ["Name"], "context": ["Rune Name"]},
    {"file": "objects.txt", "fields": ["Name"],
     "id": ["Name"], "context": []},
    {"file": "shrines.txt", "fields": ["StringName", "StringPhrase"],
     "id": ["Name"], "context": []},
    {"file": "charstats.txt",
     "fields": ["StrAllSkills", "StrSkillTab1", "StrSkillTab2", "StrSkillTab3", "StrClassOnly"],
     "id": ["class"], "context": []},
    {"file": "hireling.txt", "fields": ["NameFirst", "NameLast"],
     "id": ["Hireling"], "context": ["HireDesc"]},
    {"file": "pettype.txt",
     "fields": ["name", "overridename1", "overridename2", "overridename3", "overridename4"],
     "id": ["pet type"], "context": ["baseicon"]},
    {"file": "superuniques.txt", "fields": ["Name"],
     "id": ["Name"], "context": []},
    {"file": "levelgroups.txt", "fields": ["NameString"],
     "id": ["Name"], "context": []},
    {"file": "montype.txt", "fields": ["strplur"],
     "id": ["Name"], "context": []},
]


def load_strings(path):
    """返回 {Key: [(file, entry), ...]}，忽略非列表的 MANIFEST.json。"""
    index = defaultdict(list)
    for p in sorted(path.glob("*.json")):
        if p.name == "MANIFEST.json":
            continue
        data = json.loads(p.read_text(encoding="utf-8-sig"))
        if not isinstance(data, list):
            continue
        for entry in data:
            key = entry.get("Key")
            if key:
                index[key].append((p.name, entry))
    return index


def read_table(path):
    if not path.exists():
        return [], []
    with open(path, encoding="utf-8-sig", errors="replace", newline="") as fh:
        reader = csv.reader(fh, delimiter="\t")
        header = next(reader, [])
        rows = [row for row in reader if any(cell.strip() for cell in row)]
    return header, rows


def cell(row, idx):
    return row[idx].strip() if 0 <= idx < len(row) else ""


def clean(value):
    return (value or "").strip()


def make_row_key(header, row, cols):
    parts = []
    for name in cols:
        if name in header:
            value = cell(row, header.index(name))
            if value:
                parts.append(value)
    return "|".join(parts)


def make_context(header, row, cols):
    parts = []
    for name in cols:
        if name in header:
            value = cell(row, header.index(name))
            if value:
                parts.append(f"{name}={value}")
    return "; ".join(parts)


def official_values(entries):
    for _, entry in entries:
        return entry.get("enUS") or "", entry.get("zhCN") or "", _
    return "", "", ""


def audit_skills(data_dir, esr, off, report):
    skills_path = data_dir / "skills.txt"
    desc_path = data_dir / "skilldesc.txt"
    sh, sr = read_table(skills_path)
    dh, dr = read_table(desc_path)
    if "skilldesc" not in sh or "skilldesc" not in dh:
        return
    si = sh.index("skilldesc")
    skill_col = sh.index("skill") if "skill" in sh else None
    used = defaultdict(set)
    for row in sr:
        desc_id = cell(row, si)
        if not desc_id:
            continue
        skill_name = cell(row, skill_col) if skill_col is not None else ""
        used[desc_id].add(skill_name or desc_id)
    fields = [c for c in dh if re.fullmatch(
        r"(?:str (?:name|short|long|alt)|(?:desctext|dsc2text|dsc3text)[ab]\d+)", c)]
    di = dh.index("skilldesc")
    for row in dr:
        desc_id = cell(row, di)
        if desc_id not in used:
            continue
        for field in fields:
            value = clean(cell(row, dh.index(field)))
            if not value:
                continue
            add_reference(report, esr, off, "skilldesc.txt", field,
                          "|".join([desc_id, field]), value,
                          "skill=" + ",".join(sorted(used[desc_id])))


def add_reference(report, esr, off, file, field, row_key, value, context):
    if value in esr:
        return
    if value in off:
        status = "official_only"
        en, zh, ofile = official_values(off[value])
        desc = f"官方 {ofile}：enUS={en!r}；zhCN={zh!r}"
    else:
        status = "missing"
        en = zh = ofile = ""
        desc = "ESR 与官方均无该 Key"
    report.append([file, field, row_key, value, status, ofile, en, zh, context, desc])


def main():
    ap = argparse.ArgumentParser(description="审计数据表引用的字符串 Key")
    ap.add_argument("--esr", default=str(DEFAULT_ESR))
    ap.add_argument("--official", default=str(DEFAULT_OFFICIAL))
    ap.add_argument("--data-dir", default=str(DEFAULT_DATA))
    ap.add_argument("--out-dir", default=str(REPO / "i18n" / "reports"))
    ap.add_argument("--fail-on-missing", action="store_true",
                    help="发现 missing/official_only 时返回 1")
    args = ap.parse_args()

    esr = load_strings(Path(args.esr))
    off = load_strings(Path(args.official))
    data_dir = Path(args.data_dir)
    report = []

    for spec in SPECS:
        header, rows = read_table(data_dir / spec["file"])
        if not header:
            continue
        for field in spec["fields"]:
            if field not in header:
                continue
            fi = header.index(field)
            for row in rows:
                value = clean(cell(row, fi))
                if not value:
                    continue
                add_reference(report, esr, off, spec["file"], field,
                              make_row_key(header, row, spec["id"]), value,
                              make_context(header, row, spec["context"]))

    audit_skills(data_dir, esr, off, report)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "data-audit.csv"
    columns = ["file", "field", "row_key", "value_key", "status",
               "official_file", "official_enUS", "official_zhCN", "context", "detail"]
    with open(out_path, "w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(columns)
        writer.writerows(report)

    counts = Counter((row[0], row[1], row[4]) for row in report)
    total = Counter(row[4] for row in report)
    print(f"缺失引用总数：{len(report)}（missing={total['missing']}，official_only={total['official_only']}）")
    print(f"输出：{out_path}")
    for (file, field, status), n in sorted(counts.items()):
        print(f"  {file}:{field}: {status} x {n}")

    if args.fail_on_missing and report:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
