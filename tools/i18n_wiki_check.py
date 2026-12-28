#!/usr/bin/env python3
"""只读审计 ESR wiki 插件 zhCN 文本与英文基准。

检查 wiki-data.txt、cube-wiki-data.txt 与 ui-strings.txt 的编码、行结构、
列数、控制符、颜色码、术语、符文名与未译英文。
本脚本不修改任何插件文件；结果写入 i18n/reports/（已被 .gitignore 忽略）。
默认不因 error 返回非零；使用 --strict 时存在 error 返回 1。
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

from i18n_audit_common import (
    COLOR_RE,
    DEFAULT_EXCEL,
    DEFAULT_STRINGS,
    DEFAULT_TERMS,
    PLACEHOLDER_RE,
    REPO,
    TermAuditor,
    build_code_set,
    build_rune_map,
    clip,
    file_meta,
    find_rune_names,
    has_cjk,
    is_whitelisted_english,
    load_terms,
    write_baseline_csv,
)

DEFAULT_PLUGIN = REPO / "d2rloader" / "plugins" / "esr-wiki-overlay"
DEFAULT_ZH_LOCALE = DEFAULT_PLUGIN / "locales" / "zhCN"
ASCII_WORD_RE = re.compile(r"[A-Za-z]{2,}")


def read_text_checked(path: Path) -> tuple[str | None, list[tuple[str, str, str]]]:
    """读取文件并检查 BOM、CRLF、末尾换行。返回 (文本, 问题列表)。"""
    issues: list[tuple[str, str, str]] = []
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        issues.append(("encoding_bom", "error", "文件含 UTF-8 BOM"))
    if b"\r\n" in raw:
        issues.append(("crlf", "error", "文件含 CRLF 换行"))
    if not raw.endswith(b"\n"):
        issues.append(("no_trailing_newline", "warning", "文件末尾缺少换行"))
    try:
        return raw.decode("utf-8-sig"), issues
    except UnicodeDecodeError as exc:
        issues.append(("encoding_error", "error", f"UTF-8 解码失败: {exc}"))
        return None, issues


def split_lines(text: str) -> list[str]:
    """按 LF 分行；只移除末尾换行产生的空元素。

    不能使用 splitlines()：Python 会把 wiki 字段分隔符 \\x1e 视为行边界。
    """
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def audit_wiki_data(
    en_path: Path,
    zh_path: Path,
    label: str,
    codes: set[str],
    auditor: TermAuditor,
    rune_map: dict[str, set[str]],
    add,
) -> None:
    if not en_path.exists():
        add(zh_path.name, 0, "missing_base_file", "error", f"英文基准缺失: {en_path.name}")
        return
    if not zh_path.exists():
        add(zh_path.name, 0, "missing_file", "error", f"中文文件缺失: {zh_path}")
        return

    en_text, _ = read_text_checked(en_path)
    zh_text, issues = read_text_checked(zh_path)
    for code, severity, detail in issues:
        add(zh_path.name, 0, code, severity, detail)
    if en_text is None or zh_text is None:
        return

    en_lines = split_lines(en_text)
    zh_lines = split_lines(zh_text)
    if len(en_lines) != len(zh_lines):
        add(
            zh_path.name,
            0,
            "line_count_drift",
            "error",
            f"{label} 行数不一致: 英文 {len(en_lines)} 中文 {len(zh_lines)}",
        )
        return

    if label == "cube-wiki-data.txt":
        en_recipes = sum(1 for line in en_lines if line.startswith("LINE\tR\t"))
        zh_recipes = sum(1 for line in zh_lines if line.startswith("LINE\tR\t"))
        if en_recipes != zh_recipes:
            add(
                zh_path.name,
                0,
                "recipe_count_drift",
                "error",
                f"{label} LINE R 配方数不一致: 英文 {en_recipes} 中文 {zh_recipes}",
            )

    for idx, (en_line, zh_line) in enumerate(zip(en_lines, zh_lines), 1):
        ef = en_line.split("\t")
        zf = zh_line.split("\t")
        etype = ef[0]
        if zf[0] != etype:
            add(
                zh_path.name,
                idx,
                "line_type_drift",
                "error",
                f"行类型不一致: 英文 {ef[0]!r} 中文 {zf[0]!r}",
            )
            continue

        if len(ef) != len(zf):
            if etype == "BLOCK" and len(zf) == len(ef) - 1:
                add(
                    zh_path.name,
                    idx,
                    "block_column_drift",
                    "warning",
                    f"{label} BLOCK 列数 英文 {len(ef)} 中文 {len(zf)}（已知基线：中文少一空列）",
                )
            else:
                add(
                    zh_path.name,
                    idx,
                    "column_drift",
                    "error",
                    f"列数不一致: 英文 {len(ef)} 中文 {len(zf)}",
                )

        for ch, name in (("\x1e", "材料分隔符"), ("\x1f", "输出分隔符")):
            en_count, zh_count = en_line.count(ch), zh_line.count(ch)
            if en_count != zh_count:
                add(
                    zh_path.name,
                    idx,
                    "control_char_drift",
                    "error",
                    f"{name} 数量不一致: 英文 {en_count} 中文 {zh_count}",
                )

        en_colors = Counter(COLOR_RE.findall(en_line))
        zh_colors = Counter(COLOR_RE.findall(zh_line))
        if en_colors != zh_colors:
            add(
                zh_path.name,
                idx,
                "color_mismatch",
                "error",
                f"颜色码计数不一致: 英文 {dict(en_colors)} 中文 {dict(zh_colors)}",
            )

        if etype in ("PAGE", "BLOCK", "RUNE", "IMG") and len(ef) >= 2 and len(zf) >= 2:
            if ef[1] != zf[1]:
                add(
                    zh_path.name,
                    idx,
                    "record_id_drift",
                    "error",
                    f"{etype} 键/ID 不一致: 英文 {ef[1]!r} 中文 {zf[1]!r}",
                )

        if etype == "LINE" and len(ef) >= 3 and len(zf) >= 3:
            if ef[1] != zf[1]:
                add(
                    zh_path.name,
                    idx,
                    "line_subtype_drift",
                    "error",
                    f"LINE 子类型不一致: 英文 {ef[1]!r} 中文 {zf[1]!r}",
                )

        if etype == "ENTRY":
            if ef[3:] != zf[3:]:
                add(
                    zh_path.name,
                    idx,
                    "entry_flag_drift",
                    "error",
                    f"ENTRY 标记不一致: 英文 {ef[3:]} 中文 {zf[3:]}",
                )

        if label == "cube-wiki-data.txt" and etype == "LINE" and len(ef) >= 3 and ef[1] == "R":
            for lang, raw_line in (("英文", en_line), ("中文", zh_line)):
                parts = raw_line.split("\t", 2)
                line_text = parts[2] if len(parts) == 3 else ""
                inputs, sep, outputs = line_text.partition("\x1f")
                if sep != "\x1f" or "\x1f" in outputs or not inputs.strip() or not outputs.strip():
                    add(
                        zh_path.name,
                        idx,
                        "recipe_format_invalid",
                        "error",
                        f"LINE R 配方格式错误（{lang}）: 需恰好一个 \\x1f 且输入输出非空",
                        raw_line,
                        raw_line,
                    )

        def check_cell(cell_index: int, name: str) -> None:
            if len(ef) <= cell_index or len(zf) <= cell_index:
                return
            e = ef[cell_index].strip()
            z = zf[cell_index].strip()
            if not e or e != z or has_cjk(z):
                return
            if not ASCII_WORD_RE.search(z):
                return
            if is_whitelisted_english(z, codes):
                return
            add(
                zh_path.name,
                idx,
                "untranslated_english",
                "warning",
                f"{etype}.{name} 未译",
                e,
                z,
            )

        if etype == "PAGE":
            check_cell(2, "title")
        elif etype == "ENTRY":
            check_cell(1, "title")
            check_cell(2, "subtitle")
        elif etype == "BLOCK":
            # 字段 5（tier）与 6（family）由插件按英文键匹配，保留英文。
            check_cell(2, "title")
            check_cell(3, "subtitle")
            check_cell(4, "section")
        elif etype == "FIELD":
            check_cell(1, "label")
            check_cell(2, "value")
        elif etype == "LINE":
            check_cell(2, "text")
        elif etype == "NOTE":
            check_cell(1, "text")
        elif etype == "TAG":
            check_cell(1, "text")

        for term, old in auditor.hits(en_line, zh_line):
            add(
                zh_path.name,
                idx,
                "old_term",
                "warning",
                f"{etype} 术语 {term['enUS']} → {term['zhCN']}（旧译 {old}）",
                en_line,
                zh_line,
            )
        for rune_name, expected in find_rune_names(en_line, zh_line, rune_map):
            add(
                zh_path.name,
                idx,
                "rune_name",
                "warning",
                f"{etype} 符文 {rune_name} 应为 {expected}",
                en_line,
                zh_line,
            )


def audit_ui_strings(
    zh_dir: Path,
    codes: set[str],
    auditor: TermAuditor,
    add,
) -> None:
    path = zh_dir / "ui-strings.txt"
    if not path.exists():
        add(path.name, 0, "missing_file", "error", f"中文文件缺失: {path}")
        return
    text, issues = read_text_checked(path)
    for code, severity, detail in issues:
        add(path.name, 0, code, severity, detail)
    if text is None:
        return

    entries: list[tuple[int, str, str]] = []
    for idx, line in enumerate(split_lines(text), 1):
        if not line or line.startswith("#"):
            continue
        key, sep, value = line.partition("\t")
        if not sep:
            add(path.name, idx, "malformed_line", "error", "行缺少制表符分隔")
            continue
        entries.append((idx, key, value))

    key_counts = Counter(key for _, key, _ in entries)
    for key, count in sorted(key_counts.items()):
        if count > 1:
            add(path.name, 0, "duplicate_key", "warning", f"键重复 {count} 次: {key}")

    zh_keys = set(key_counts)
    other_keys: set[str] = set()
    locales_dir = zh_dir.parent
    if locales_dir.is_dir():
        for sibling in sorted(locales_dir.iterdir()):
            if not sibling.is_dir() or sibling.resolve() == zh_dir.resolve():
                continue
            other = sibling / "ui-strings.txt"
            if not other.exists():
                continue
            other_text, _ = read_text_checked(other)
            if other_text is None:
                continue
            for line in split_lines(other_text):
                if not line or line.startswith("#"):
                    continue
                key, sep, _ = line.partition("\t")
                if sep:
                    other_keys.add(key)
    if other_keys:
        missing = sorted(other_keys - zh_keys)
        extra = sorted(zh_keys - other_keys)
        if missing:
            add(path.name, 0, "ui_key_missing", "warning", f"其他语言存在但 zhCN 缺失: {missing[:12]}")
        if extra:
            add(path.name, 0, "ui_key_extra", "warning", f"zhCN 独有键: {extra[:12]}")

    for idx, key, value in entries:
        key_ph = Counter(PLACEHOLDER_RE.findall(key))
        value_ph = Counter(PLACEHOLDER_RE.findall(value))
        if key_ph != value_ph:
            add(
                path.name,
                idx,
                "placeholder_mismatch",
                "error",
                f"占位符不一致: 键 {dict(key_ph)} 值 {dict(value_ph)}",
                key,
                value,
            )
        for term, old in auditor.hits(key, value):
            add(
                path.name,
                idx,
                "old_term",
                "warning",
                f"术语 {term['enUS']} → {term['zhCN']}（旧译 {old}）",
                key,
                value,
            )
        if key == value and not is_whitelisted_english(value, codes) and ASCII_WORD_RE.search(value):
            add(path.name, idx, "untranslated_same", "warning", "键与值相同且未译", key, value)
        elif (
            key != value
            and value
            and not has_cjk(value)
            and ASCII_WORD_RE.search(value)
            and not is_whitelisted_english(value, codes)
        ):
            add(path.name, idx, "untranslated_english", "warning", "值疑似未译", key, value)


def main() -> int:
    ap = argparse.ArgumentParser(description="只读审计 ESR wiki 插件 zhCN 文本与英文基准")
    ap.add_argument("--plugin", type=Path, default=DEFAULT_PLUGIN, help="esr-wiki-overlay 插件目录")
    ap.add_argument("--zh", type=Path, default=None, help="zhCN 语言目录，默认 <plugin>/locales/zhCN")
    ap.add_argument("--terms", type=Path, default=DEFAULT_TERMS, help="docs 术语映射 CSV")
    ap.add_argument("--strings", type=Path, default=DEFAULT_STRINGS, help="游戏 strings 目录")
    ap.add_argument("--excel", type=Path, default=DEFAULT_EXCEL, help="游戏 excel 目录")
    ap.add_argument("--out-dir", type=Path, default=REPO / "i18n" / "reports", help="报告输出目录")
    ap.add_argument("--write-baseline", type=Path, default=None, help="写入文件哈希/行数/编码基线 CSV")
    ap.add_argument("--strict", action="store_true", help="存在 error 时返回 1")
    args = ap.parse_args()

    plugin_dir: Path = args.plugin.resolve()
    zh_dir: Path = (args.zh or (plugin_dir / "locales" / "zhCN")).resolve()
    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    terms = load_terms(args.terms)
    auditor = TermAuditor(terms)
    codes = build_code_set(args.excel)
    rune_map = build_rune_map(args.strings)

    rows: list[list] = []
    counts: Counter[tuple[str, str]] = Counter()

    def add(
        file: str,
        line: int,
        code: str,
        severity: str,
        detail: str,
        en: str = "",
        zh: str = "",
    ) -> None:
        rows.append([file, line, code, severity, detail, clip(en), clip(zh)])
        counts[(code, severity)] += 1

    audit_wiki_data(
        plugin_dir / "wiki-data.txt",
        zh_dir / "wiki-data.txt",
        "wiki-data.txt",
        codes,
        auditor,
        rune_map,
        add,
    )
    audit_wiki_data(
        plugin_dir / "cube-wiki-data.txt",
        zh_dir / "cube-wiki-data.txt",
        "cube-wiki-data.txt",
        codes,
        auditor,
        rune_map,
        add,
    )
    audit_ui_strings(zh_dir, codes, auditor, add)

    def record_counts(text: str) -> Counter:
        return Counter(line.split("\t", 1)[0] for line in split_lines(text) if line)

    def compare_record_counts(name: str, en_path: Path, zh_path: Path) -> None:
        if not en_path.exists() or not zh_path.exists():
            return
        en_text, _ = read_text_checked(en_path)
        zh_text, _ = read_text_checked(zh_path)
        if en_text is None or zh_text is None:
            return
        en_counts = record_counts(en_text)
        zh_counts = record_counts(zh_text)
        if en_counts != zh_counts:
            detail = []
            for key in sorted(set(en_counts) | set(zh_counts)):
                if en_counts.get(key, 0) != zh_counts.get(key, 0):
                    detail.append(f"{key} {en_counts.get(key, 0)}→{zh_counts.get(key, 0)}")
            add(
                name,
                0,
                "record_count_drift",
                "error",
                f"行类型计数不一致: {'，'.join(detail[:12])}",
            )

    compare_record_counts(
        "wiki-data.txt",
        plugin_dir / "wiki-data.txt",
        zh_dir / "wiki-data.txt",
    )
    compare_record_counts(
        "cube-wiki-data.txt",
        plugin_dir / "cube-wiki-data.txt",
        zh_dir / "cube-wiki-data.txt",
    )

    report_path = out_dir / "wiki-check.csv"
    with report_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["file", "line", "code", "severity", "detail", "enUS", "zhCN"])
        writer.writerows(rows)

    summary_path = out_dir / "wiki-summary.csv"
    with summary_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["code", "severity", "count"])
        for (code, severity), count in sorted(counts.items()):
            writer.writerow([code, severity, count])

    errors = sum(count for (_, sev), count in counts.items() if sev == "error")
    warnings = sum(count for (_, sev), count in counts.items() if sev == "warning")
    print(f"wiki 审计：error {errors} / warning {warnings}；报告 {report_path}")
    for (code, severity), count in sorted(counts.items()):
        print(f"  {severity:7s} {code:28s} {count}")

    for name in ("wiki-data.txt", "cube-wiki-data.txt", "ui-strings.txt"):
        path = zh_dir / name
        if not path.exists():
            continue
        text, _ = read_text_checked(path)
        if text is None:
            continue
        lines = split_lines(text)
        if name == "ui-strings.txt":
            entries = sum(1 for line in lines if line and not line.startswith("#"))
            print(f"  {name}: 条目 {entries}")
        else:
            records = record_counts(text)
            order = ("PAGE", "ENTRY", "BLOCK", "FIELD", "LINE", "NOTE", "TAG", "RUNE", "IMG")
            parts = [f"{key} {records[key]}" for key in order if records.get(key)]
            parts += [f"{key} {count}" for key, count in sorted(records.items()) if key not in order]
            if name == "cube-wiki-data.txt":
                recipes = sum(1 for line in lines if line.startswith("LINE\tR\t"))
                parts.append(f"LINE R {recipes}")
            print(f"  {name}: {', '.join(parts)}")

    if args.write_baseline:
        baseline_sources = [
            ("wiki-en", plugin_dir / "wiki-data.txt"),
            ("wiki-en", plugin_dir / "cube-wiki-data.txt"),
            ("wiki-zh", zh_dir / "wiki-data.txt"),
            ("wiki-zh", zh_dir / "cube-wiki-data.txt"),
            ("wiki-zh", zh_dir / "ui-strings.txt"),
        ]
        baseline_rows = [file_meta(path, scope) for scope, path in baseline_sources if path.exists()]
        write_baseline_csv(args.write_baseline, baseline_rows)
        print(f"文件基线：{args.write_baseline}")

    if args.strict and errors:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
