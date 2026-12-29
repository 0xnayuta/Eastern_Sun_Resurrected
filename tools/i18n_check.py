#!/usr/bin/env python3
"""检查 ESR 简体中文字符串：结构、占位符、官方对照、术语、禁用词、override。

用法（在仓库根）：
    python tools/i18n_check.py
    python tools/i18n_check.py --out-dir i18n/reports --no-fail

输出：
    i18n/reports/check-report.csv   file,key,code,severity,detail,official_zhCN,esr_zhCN
    i18n/reports/check-summary.csv  code,severity,count

退出码：有 error 时返回 1；--no-fail 时始终返回 0。
"""
import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DEFAULT_OFFICIAL = REPO / "i18n" / "official" / "3.4.95041"
DEFAULT_ESR = REPO / "Eastern_Sun_Resurrected.mpq" / "data" / "local" / "lng" / "strings"
DEFAULT_GLOSSARY = REPO / "i18n" / "glossary.csv"
DEFAULT_OVERRIDES = REPO / "i18n" / "overrides.csv"

# D2R 占位符：%d/%i/%s/%f、%%、以及 %0/%1 位置引用
PLACEHOLDER = re.compile(r"%(?:%|\d+|(?:\d+\$)?[-+0#]*\d*(?:\.\d+)?[diouxXeEfFgGaAcspn])")
BANNED = {
    "生命值": "官方 Life 为“生命”、Vitality 为“活力”",
    "魔法值": "官方 Mana 为“法力”",
    "光照半径": "官方 Light Radius 为“照亮范围”",
    "攻击评级": "官方 Attack Rating 为“命中值”",
}
BANNED_PREFIXES = ("ModStr", "Modstr", "ModStre", "ItemStats")


def placeholders(text):
    c = Counter()
    for m in PLACEHOLDER.finditer(text or ""):
        tok = m.group(0)
        if tok == "%%":
            c["%%"] += 1
        elif re.fullmatch(r"%\d+", tok):
            c["%pos"] += 1
        elif tok == "%+d":
            # enUS 常写字面加号，zhCN 用带符号格式，校验时视为同一占位符
            c["%d"] += 1
        else:
            c[tok] += 1
    return c


def load_dir(path):
    files = {}
    for p in sorted(path.glob("*.json")):
        if p.name == "MANIFEST.json":
            continue
        try:
            data = json.loads(open(p, encoding="utf-8-sig").read())
        except Exception as exc:  # noqa: BLE001 - 报告原始解析错误
            files[p.name] = {"__error__": str(exc)}
            continue
        index, dups = {}, Counter()
        for e in data:
            key = e.get("Key")
            if key in index:
                dups[key] += 1
            index[key] = e
        files[p.name] = {"index": index, "dups": dups}
    return files


def load_overrides(path):
    if not path.exists():
        return set()
    with open(path, encoding="utf-8-sig") as f:
        return {(r.get("file", ""), r.get("key", "")) for r in csv.DictReader(f) if r.get("key")}


def load_glossary(path):
    if not path.exists():
        return {}
    with open(path, encoding="utf-8-sig") as f:
        return {r["key"]: r for r in csv.DictReader(f)}


def main():
    ap = argparse.ArgumentParser(description="检查 ESR 简中字符串")
    ap.add_argument("--official", default=str(DEFAULT_OFFICIAL))
    ap.add_argument("--esr", default=str(DEFAULT_ESR))
    ap.add_argument("--glossary", default=str(DEFAULT_GLOSSARY))
    ap.add_argument("--overrides", default=str(DEFAULT_OVERRIDES))
    ap.add_argument("--out-dir", default=str(REPO / "i18n" / "reports"))
    ap.add_argument("--no-fail", action="store_true", help="有 error 也返回 0")
    args = ap.parse_args()

    official = load_dir(Path(args.official))
    esr = load_dir(Path(args.esr))
    overrides = load_overrides(Path(args.overrides))
    glossary = load_glossary(Path(args.glossary))

    locked = {k: (r["esr_zhCN"] or r["official_zhCN"]) for k, r in glossary.items() if r.get("status") == "locked"}

    report = []
    counts = Counter()

    def add(file, key, code, severity, detail, off_val="", esr_val=""):
        report.append([file, key, code, severity, detail, off_val, esr_val])
        counts[(code, severity)] += 1

    for name, payload in esr.items():
        if "__error__" in payload:
            add(name, "", "json_parse_error", "error", payload["__error__"])
            continue
        index = payload["index"]
        for key, dups in payload["dups"].items():
            add(name, key, "duplicate_key", "warning", f"重复 {dups} 次，游戏取哪条未验证")
        off_index = official.get(name, {}).get("index", {})
        for key, e in index.items():
            if not isinstance(key, str) or not key:
                add(name, str(key), "missing_key", "error", "Key 缺失或非字符串")
                continue
            zh = e.get("zhCN") or ""
            en = e.get("enUS") or ""
            off = off_index.get(key)
            off_zh = (off.get("zhCN") or "") if off else ""
            if not zh:
                add(name, key, "missing_zhCN", "warning", "缺少 zhCN，将回退 enUS", off_zh, zh)
            else:
                # 占位符：官方 zhCN 与 enUS 不一致时，ESR 与官方不同但同 enUS 记为 warning
                act, en_ph = placeholders(zh), placeholders(en)
                if off_zh:
                    off_ph = placeholders(off_zh)
                    if off_ph != en_ph:
                        if act == off_ph:
                            pass
                        elif act == en_ph:
                            add(name, key, "official_placeholder_divergence", "warning",
                                "官方 zhCN 与 enUS 占位符不同，ESR 采用 enUS 格式", off_zh, zh)
                        else:
                            add(name, key, "placeholder_mismatch", "error",
                                f"官方 {dict(off_ph)} / enUS {dict(en_ph)}，实际 {dict(act)}", off_zh, zh)
                    elif act != en_ph:
                        add(name, key, "placeholder_mismatch", "error",
                            f"期望 {dict(en_ph)}，实际 {dict(act)}", off_zh, zh)
                elif act != en_ph:
                    add(name, key, "placeholder_mismatch", "error",
                        f"期望 {dict(en_ph)}，实际 {dict(act)}", off_zh, zh)
            # 颜色码：enUS 与 zhCN 的 ÿc 标记应一一对应，丢失会改变显示颜色
            if zh and en and Counter(re.findall(r"ÿc[0-9a-zA-Z;:@]", en)) != Counter(re.findall(r"ÿc[0-9a-zA-Z;:@]", zh)):
                add(name, key, "color_mismatch", "error",
                    f"enUS {len(re.findall(r'ÿc[0-9a-zA-Z;:@]', en))} 个 / zhCN {len(re.findall(r'ÿc[0-9a-zA-Z;:@]', zh))} 个", off_zh, zh)
            # 禁用词（仅物品词条/需求格式串）
            if key.startswith(BANNED_PREFIXES) and (name, key) not in overrides:
                for term, why in BANNED.items():
                    if term in zh:
                        add(name, key, "banned_term", "error", f"“{term}”：{why}", off_zh, zh)
            # 锁定术语
            if key in locked and zh and zh != locked[key] and (name, key) not in overrides:
                add(name, key, "glossary_lock_violation", "error",
                    "与 glossary 锁定值不一致", locked[key], zh)
            # 官方对照：enUS 相同但简中不同
            if off and off.get("enUS") == en and off_zh != zh and (name, key) not in overrides:
                add(name, key, "official_mismatch", "warning", "与官方简中不同，待评审", off_zh, zh)

    # 跨文件检查：官方与 ESR 可能把同一 Key 放在不同文件，同文件配对会漏检
    # chinese-overlay.json 为 ESR 旧版残留层，按约定不参与告警，仅在清单中列出
    SKIP_FILE = "chinese-overlay.json"

    def global_index(files):
        g = defaultdict(list)
        for name, payload in files.items():
            if "__error__" in payload:
                continue
            for key, e in payload["index"].items():
                if isinstance(key, str) and key:
                    g[key].append((name, e.get("enUS") or "", e.get("zhCN") or ""))
        return g

    esr_global = global_index(esr)
    off_global = global_index(official)
    conflict_rows = []
    seen_miss = set()
    for key, entries in esr_global.items():
        active = [(f, en, zh) for f, en, zh in entries if f != SKIP_FILE]
        active_files = {f for f, _, _ in active}
        active_zh = {zh for _, _, zh in active}
        if len(active_files) > 1 and len(active_zh) > 1:
            detail = "；".join(f"{f}: {zh}" for f, _, zh in entries)
            if not any((f, key) in overrides for f in active_files):
                add(",".join(sorted(active_files)), key, "cross_file_conflict", "warning",
                    "同 Key 在多文件取值不同：" + detail)
            conflict_rows.append([key, "conflict", ",".join(f for f, _, _ in entries), detail])
        if key in off_global:
            off_files = {f for f, _, _ in off_global[key]}
            for f, en, zh in active:
                if not en or f in off_files or (f, key) in overrides or (f, key, en) in seen_miss:
                    continue
                for of, oen, ozh in off_global[key]:
                    if oen == en and ozh != zh:
                        add(f, key, "cross_file_miss", "warning", f"官方位于 {of}", ozh, zh)
                        conflict_rows.append([key, f"miss:{f}", of, f"ESR {zh} / 官方 {ozh}"])
                        seen_miss.add((f, key, en))
                        break
    # override 有效性
    for file, key in overrides:
        if not file or not key:
            add("", key, "override_incomplete", "warning", "file 或 key 为空")
            continue
        payload = esr.get(file)
        exists = payload and "__error__" not in payload and key in payload["index"]
        if not exists:
            add(file, key, "override_target_missing", "error", "override 指向不存在的条目")
            continue
        zh = payload["index"][key].get("zhCN") or ""
        off = official.get(file, {}).get("index", {}).get(key)
        off_zh = (off.get("zhCN") or "") if off else ""
        off_en = (off.get("enUS") or "") if off else ""
        esr_en = payload["index"][key].get("enUS") or ""
        if zh and off_zh and zh == off_zh and off_en == esr_en and not any(t in zh for t in BANNED):
            add(file, key, "override_unused", "warning", "enUS 与简中均与官方相同，override 已无必要")

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "check-report.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["file", "key", "code", "severity", "detail", "official_zhCN", "esr_zhCN"])
        w.writerows(report)
    with open(out_dir / "cross-file-conflicts.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["key", "kind", "files", "detail"])
        w.writerows(conflict_rows)
    with open(out_dir / "check-summary.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["code", "severity", "count"])
        for (code, sev), n in sorted(counts.items()):
            w.writerow([code, sev, n])

    errors = sum(n for (_, sev), n in counts.items() if sev == "error")
    warnings = sum(n for (_, sev), n in counts.items() if sev == "warning")
    print(f"ESR 文件 {len(esr)} 个，官方文件 {len(official)} 个")
    for (code, sev), n in sorted(counts.items()):
        print(f"  {sev:7} {code:24} {n}")
    print(f"error {errors}，warning {warnings}")
    if errors:
        print("前 10 个 error：")
        shown = 0
        for r in report:
            if r[3] == "error":
                print(f"  {r[0]} {r[1]} {r[2]}: {r[4]}")
                shown += 1
                if shown >= 10:
                    break
    if errors and not args.no_fail:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
