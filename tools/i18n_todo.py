#!/usr/bin/env python3
"""从官方对照台账生成按优先级分组的待改清单。

用法（在仓库根）：
    python tools/i18n_todo.py

输入：i18n/reports/official-vs-esr.csv
输出：i18n/reports/todo-batch1.csv ... todo-batch4.csv

只收录 status=translation_diff（enUS 相同、可直接采用官方简中）。
enus_changed 不能直接套官方文本，需另行重译。
"""
import argparse
import csv
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BATCHES = [
    ("batch1", ["item-modifiers.json", "ui.json", "ui-controller.json"],
     "ItemStats/ModStr 与 UI 固定文本"),
    ("batch2", ["skills.json"], "技能名与技能描述"),
    ("batch3", ["item-names.json", "item-nameaffixes.json"], "物品名与词缀名"),
]
REST = ("batch4", "其余文件（怪物、关卡、任务、对话等）")


def load_overrides(path):
    if not path.exists():
        return set()
    with open(path, encoding="utf-8-sig") as f:
        return {(r["file"], r["key"]) for r in csv.DictReader(f) if r.get("key")}


def main():
    ap = argparse.ArgumentParser(description="生成分批次待改清单")
    ap.add_argument("--ledger", default=str(REPO / "i18n" / "reports" / "official-vs-esr.csv"))
    ap.add_argument("--out-dir", default=str(REPO / "i18n" / "reports"))
    ap.add_argument("--overrides", default=str(REPO / "i18n" / "overrides.csv"))
    args = ap.parse_args()
    overrides = load_overrides(Path(args.overrides))

    assigned = {}
    for name, files, desc in BATCHES:
        for f in files:
            assigned[f] = (name, desc)

    buckets = {name: [] for name, _, _ in BATCHES}
    buckets[REST[0]] = []
    with open(args.ledger, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["status"] != "translation_diff":
                continue
            if (r["file"], r["key"]) in overrides:
                continue
            if not (r["enUS"] or "").strip() and not (r["esr_zhCN"] or "").strip():
                continue
            name = assigned.get(r["file"], (REST[0], REST[1]))[0]
            buckets[name].append(r)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    order = [name for name, _, _ in BATCHES] + [REST[0]]
    descs = {name: d for name, _, d in BATCHES}
    descs[REST[0]] = REST[1]
    for name in order:
        rows = sorted(buckets[name], key=lambda r: (r["file"], r["key"]))
        with open(out_dir / f"todo-{name}.csv", "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["file", "key", "action", "enUS", "official_zhCN", "esr_zhCN"])
            for r in rows:
                action = "apply_official" if r["official_zhCN"] else "retranslate"
                w.writerow([r["file"], r["key"], action, r["enUS"], r["official_zhCN"], r["esr_zhCN"]])
        print(f"{name}: {len(rows):5d} 条  {descs[name]}")


if __name__ == "__main__":
    main()
