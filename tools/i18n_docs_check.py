#!/usr/bin/env python3
"""只读审计 docs/zhCN 与英文源的结构、链接、术语和 drop-finder 数据。

本脚本不修改任何 docs 文件；结果写入 i18n/reports/（已被 .gitignore 忽略）。
默认不因 error 返回非零；使用 --strict 时存在 error 返回 1。
"""

from __future__ import annotations

import argparse
import csv
import json
import posixpath
import re
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

from i18n_audit_common import (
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
    numeric_tokens,
    write_baseline_csv,
)

VOID_TAGS = {
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "param",
    "source",
    "track",
    "wbr",
}
BLOCK_TAGS = {
    "address",
    "article",
    "aside",
    "blockquote",
    "dd",
    "div",
    "dl",
    "dt",
    "fieldset",
    "figcaption",
    "figure",
    "footer",
    "form",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "header",
    "hr",
    "li",
    "main",
    "nav",
    "ol",
    "p",
    "pre",
    "section",
    "table",
    "tbody",
    "td",
    "tfoot",
    "th",
    "thead",
    "tr",
    "ul",
}
TEXT_ATTRS = ("alt", "title", "placeholder", "aria-label")
LINK_ATTRS = ("href", "src", "action", "poster", "data-src")
INLINE_ASSET_RE = re.compile(r"<(script|style)\b[^>]*>(.*?)</\1\s*>", re.I | re.S)
LANG_DIRS = {
    "enus",
    "zhcn",
    "zhtw",
    "dede",
    "eses",
    "esmx",
    "frfr",
    "itit",
    "jajp",
    "kokr",
    "plpl",
    "ptbr",
    "ruru",
}
STRUCT_TAGS = {"html", "head", "body"}


class PageParser(HTMLParser):
    """提取标签计数、块级文本、可见属性与本地链接。"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags: Counter[str] = Counter()
        self.br_count = 0
        self.ids: set[str] = set()
        self.links: list[tuple[str, str, str, int]] = []
        self.attrs: list[tuple[str, str, int]] = []
        self.nodes: list[tuple[int, str]] = []
        self.token_nodes: list[tuple[int, str]] = []
        self.signatures: list[tuple[str, ...]] = []
        self._buf: list[str] = []
        self._tok: list[str] = []
        self._sig: list[str] = []
        self._buf_line = 0
        self._skip = 0

    def _flush(self) -> None:
        text = re.sub(r"\s+", " ", "".join(self._buf)).strip()
        token_text = re.sub(r"\s+", " ", "".join(self._tok)).strip()
        if text:
            self.nodes.append((self._buf_line, text))
            self.token_nodes.append((self._buf_line, token_text))
            self.signatures.append(tuple(self._sig))
        self._buf = []
        self._tok = []
        self._sig = []
        self._buf_line = 0

    def handle_starttag(self, tag: str, attrs) -> None:
        self.tags[tag] += 1
        if tag in ("script", "style"):
            self._skip += 1
            return
        if self._skip:
            return
        line = self.getpos()[0]
        if tag == "br":
            self.br_count += 1
            if self._buf:
                self._buf.append(" ")
                self._tok.append(" ")
            return
        if tag in BLOCK_TAGS:
            self._flush()
        elif tag not in STRUCT_TAGS:
            self._sig.append(tag)
            self._tok.append(" ")
        for name, value in attrs:
            if value is None:
                continue
            if name == "id" or (tag == "a" and name == "name"):
                self.ids.add(value)
            if name in TEXT_ATTRS and value.strip():
                self.attrs.append((name, value.strip(), line))
            if name in LINK_ATTRS and value.strip():
                self.links.append((tag, name, value.strip(), line))
        if tag in VOID_TAGS:
            return

    def handle_startendtag(self, tag: str, attrs) -> None:
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        if tag in ("script", "style"):
            if self._skip:
                self._skip -= 1
            return
        if self._skip:
            return
        if tag in BLOCK_TAGS:
            self._flush()
        elif tag not in STRUCT_TAGS:
            self._tok.append(" ")

    def handle_data(self, data: str) -> None:
        if self._skip:
            return
        if data.strip():
            if not self._buf:
                self._buf_line = self.getpos()[0]
            self._buf.append(data)
            self._tok.append(data)
        elif self._buf:
            self._buf.append(" ")
            self._tok.append(" ")

    def close(self) -> None:
        super().close()
        self._flush()


def parse_page(path: Path) -> PageParser:
    parser = PageParser()
    parser.feed(path.read_text(encoding="utf-8-sig", errors="replace"))
    parser.close()
    return parser


def inline_asset_blocks(text: str) -> list[tuple[str, str, int]]:
    """提取内联 script/style 内容及起始行。"""
    blocks: list[tuple[str, str, int]] = []
    for match in INLINE_ASSET_RE.finditer(text):
        line = text.count("\n", 0, match.start()) + 1
        blocks.append((match.group(1).lower(), match.group(2), line))
    return blocks


def normalize_inline_asset(text: str) -> str:
    """归一化语言切换脚本和相对路径前缀，便于比较内联脚本/样式主体。"""
    normalized = re.sub(r'cur="[^"]+"', 'cur="XX"', text)
    normalized = re.sub(r"esr-lang-[A-Za-z0-9]+", "esr-lang-XX", normalized)
    normalized = re.sub(r"(?:\.\./)+", "", normalized)
    return normalized.strip()


def audit_text_attrs(
    en_parser: PageParser,
    zh_parser: PageParser,
    file_name: str,
    auditor: TermAuditor,
    add,
) -> None:
    """按属性名与出现顺序配对，检查可见属性中的旧术语与占位符。"""
    for attr in TEXT_ATTRS:
        en_values = [(value, line) for name, value, line in en_parser.attrs if name == attr]
        zh_values = [(value, line) for name, value, line in zh_parser.attrs if name == attr]
        if len(en_values) != len(zh_values):
            add(
                file_name,
                0,
                "attr_count_drift",
                "warning",
                f"属性 {attr} 数量不一致: 英文 {len(en_values)} 中文 {len(zh_values)}",
            )
        for (en_value, _en_line), (zh_value, zh_line) in zip(en_values, zh_values):
            for term, old in auditor.hits(en_value, zh_value):
                add(
                    file_name,
                    zh_line,
                    "old_term",
                    "warning",
                    f"属性 {attr} 术语 {term['enUS']} → {term['zhCN']}（旧译 {old}）",
                    en_value,
                    zh_value,
                )
            en_ph = Counter(PLACEHOLDER_RE.findall(en_value))
            zh_ph = Counter(PLACEHOLDER_RE.findall(zh_value))
            if en_ph != zh_ph:
                add(
                    file_name,
                    zh_line,
                    "placeholder_mismatch",
                    "error",
                    f"属性 {attr} 占位符不一致: {format_counter_diff(en_ph, zh_ph)}",
                    en_value,
                    zh_value,
                )


def read_bytes_checked(path: Path) -> tuple[str | None, list[tuple[str, str, str]]]:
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


def format_counter_diff(en: Counter, zh: Counter) -> str:
    keys = sorted(set(en) | set(zh))
    parts = []
    for key in keys:
        delta = zh.get(key, 0) - en.get(key, 0)
        if delta:
            parts.append(f"{key}:{delta:+d}")
    return " ".join(parts[:12])


def reference_target(page_path: Path, docs_dir: Path, value: str):
    """把链接/资源引用归一化为 (作用域, 目标, 锚点, 查询)。

    相对路径按 docs 根目录解析，语言目录与站点根 index.html 视为同一目标，
    这样 enUS 与 zhCN 页面的同一引用可直接比较。
    """
    parts = urlsplit(value)
    if parts.scheme or parts.netloc:
        host = parts.netloc.lower()
        if host.startswith("www."):
            host = host[4:]
        if host == "easternsunresurrected.com":
            segments = [unquote(seg) for seg in parts.path.split("/") if seg]
            if segments and segments[0].lower() in LANG_DIRS:
                segments = segments[1:]
            path = "/".join(segments)
            if path.lower() == "index.html":
                path = ""
            return ("site", path, parts.fragment, parts.query)
        return ("external", value)

    base = page_path.parent.relative_to(docs_dir).as_posix()
    if parts.path:
        target = posixpath.normpath(posixpath.join(base, unquote(parts.path)))
    else:
        target = base
    if target == ".":
        target = ""
    segments = [seg for seg in target.split("/") if seg and seg != "."]
    if segments and segments[0].lower() in LANG_DIRS:
        segments = segments[1:]
    return ("local", "/".join(segments), parts.fragment, parts.query)


def reference_counter(parser: PageParser, page_path: Path, docs_dir: Path) -> Counter:
    return Counter(
        (tag, attr, reference_target(page_path, docs_dir, value))
        for tag, attr, value, _line in parser.links
    )


def format_reference_diff(en_only: Counter, zh_only: Counter, limit: int = 4) -> str:
    parts: list[str] = []
    for (tag, attr, target), count in list(en_only.items())[:limit]:
        parts.append(f"EN 独有 {tag}[{attr}]={target} ×{count}")
    for (tag, attr, target), count in list(zh_only.items())[:limit]:
        parts.append(f"ZH 独有 {tag}[{attr}]={target} ×{count}")
    return "；".join(parts)


def extract_js_var(text: str, name: str):
    """解析 window.<name> = <JSON>; 返回 (值, 起始行, 错误)。"""
    match = re.search(rf"window\.{re.escape(name)}\s*=\s*", text)
    if not match:
        return None, 0, f"缺少 window.{name}"
    line = text.count("\n", 0, match.start()) + 1
    try:
        value, _ = json.JSONDecoder().raw_decode(text, match.end())
    except json.JSONDecodeError as exc:
        return None, line, f"window.{name} JSON 解析失败: {exc}"
    return value, line, ""


def audit_drop_finder(
    en_text: str,
    zh_text: str,
    codes: set[str],
    auditor: TermAuditor,
    add,
) -> None:
    _, _, en_lang_err = extract_js_var(en_text, "DF_LANG")
    zh_lang, _, zh_lang_err = extract_js_var(zh_text, "DF_LANG")
    if en_lang_err or zh_lang_err:
        add(0, "drop_finder_data", "error", f"DF_LANG: {en_lang_err or zh_lang_err}")
    elif zh_lang != "zhCN":
        add(0, "drop_finder_data", "error", f"DF_LANG 应为 zhCN，实际 {zh_lang!r}")

    en_ui, en_ui_line, en_ui_err = extract_js_var(en_text, "DF_UI")
    zh_ui, zh_ui_line, zh_ui_err = extract_js_var(zh_text, "DF_UI")
    if en_ui_err or zh_ui_err:
        add(zh_ui_line, "drop_finder_data", "error", f"DF_UI: {en_ui_err or zh_ui_err}")
    elif not isinstance(en_ui, dict) or not isinstance(zh_ui, dict):
        add(zh_ui_line, "drop_finder_data", "error", "DF_UI 不是对象")
    else:
        en_keys, zh_keys = set(en_ui), set(zh_ui)
        if en_keys != zh_keys:
            add(
                zh_ui_line,
                "drop_finder_data",
                "error",
                f"DF_UI 键差异: 缺 {sorted(en_keys - zh_keys)[:8]} 多 {sorted(zh_keys - en_keys)[:8]}",
            )
        for key in sorted(en_keys & zh_keys):
            en_val, zh_val = en_ui[key], zh_ui[key]
            if not isinstance(en_val, str) or not isinstance(zh_val, str):
                add(zh_ui_line, "drop_finder_data", "error", f"DF_UI.{key} 不是字符串")
                continue
            en_ph = Counter(re.findall(r"%[sd]", en_val))
            zh_ph = Counter(re.findall(r"%[sd]", zh_val))
            if en_ph != zh_ph:
                add(
                    zh_ui_line,
                    "drop_finder_data",
                    "error",
                    f"DF_UI.{key} 占位符不一致: {dict(en_ph)} vs {dict(zh_ph)}",
                )
            for term, old in auditor.hits(en_val, zh_val):
                add(
                    zh_ui_line,
                    "old_term",
                    "warning",
                    f"DF_UI.{key} 术语 {term['enUS']} → {term['zhCN']}（旧译 {old}）",
                    en_val,
                    zh_val,
                )
            if (
                en_val.strip() == zh_val.strip()
                and not has_cjk(zh_val)
                and re.search(r"[A-Za-z]{2,}", zh_val)
                and not is_whitelisted_english(zh_val, codes)
            ):
                add(
                    zh_ui_line,
                    "untranslated_english",
                    "warning",
                    f"DF_UI.{key} 未译",
                    en_val,
                    zh_val,
                )

    en_names, _, en_names_err = extract_js_var(en_text, "DF_NAMES")
    zh_names, zh_names_line, zh_names_err = extract_js_var(zh_text, "DF_NAMES")
    if en_names_err or zh_names_err:
        add(zh_names_line, "drop_finder_data", "error", f"DF_NAMES: {en_names_err or zh_names_err}")
    elif not isinstance(en_names, dict) or not isinstance(zh_names, dict):
        add(zh_names_line, "drop_finder_data", "error", "DF_NAMES 不是对象")
    else:
        en_cats, zh_cats = set(en_names), set(zh_names)
        if en_cats != zh_cats:
            add(
                zh_names_line,
                "drop_finder_data",
                "error",
                f"DF_NAMES 分类差异: 缺 {sorted(en_cats - zh_cats)} 多 {sorted(zh_cats - en_cats)}",
            )
        for cat in sorted(en_cats & zh_cats):
            en_list, zh_list = en_names[cat], zh_names[cat]
            if not isinstance(en_list, list) or not isinstance(zh_list, list):
                add(zh_names_line, "drop_finder_data", "error", f"DF_NAMES.{cat} 不是数组")
                continue
            if len(en_list) != len(zh_list):
                add(
                    zh_names_line,
                    "drop_finder_data",
                    "error",
                    f"DF_NAMES.{cat} 长度不一致: {len(en_list)} vs {len(zh_list)}",
                )
            for idx, (en_val, zh_val) in enumerate(zip(en_list, zh_list)):
                if not isinstance(en_val, str) or not isinstance(zh_val, str):
                    continue
                for term, old in auditor.hits(en_val, zh_val):
                    add(
                        zh_names_line,
                        "old_term",
                        "warning",
                        f"DF_NAMES.{cat}[{idx}] 术语 {term['enUS']} → {term['zhCN']}（旧译 {old}）",
                        en_val,
                        zh_val,
                    )
                if (
                    en_val.strip() == zh_val.strip()
                    and not has_cjk(zh_val)
                    and re.search(r"[A-Za-z]{2,}", zh_val)
                    and not is_whitelisted_english(zh_val, codes)
                ):
                    add(
                        zh_names_line,
                        "untranslated_english",
                        "warning",
                        f"DF_NAMES.{cat}[{idx}] 未译",
                        en_val,
                        zh_val,
                    )


def main() -> int:
    ap = argparse.ArgumentParser(description="只读审计 docs/zhCN 与英文源的结构、链接和术语")
    ap.add_argument("--docs", type=Path, default=REPO / "docs", help="英文 docs 目录")
    ap.add_argument("--zh", type=Path, default=None, help="简体中文目录，默认 <docs>/zhCN")
    ap.add_argument("--terms", type=Path, default=DEFAULT_TERMS, help="docs 术语映射 CSV")
    ap.add_argument("--strings", type=Path, default=DEFAULT_STRINGS, help="游戏 strings 目录")
    ap.add_argument("--excel", type=Path, default=DEFAULT_EXCEL, help="游戏 excel 目录")
    ap.add_argument("--out-dir", type=Path, default=REPO / "i18n" / "reports", help="报告输出目录")
    ap.add_argument("--write-baseline", type=Path, default=None, help="写入文件哈希/行数/编码基线 CSV")
    ap.add_argument("--strict", action="store_true", help="存在 error 时返回 1")
    args = ap.parse_args()

    docs_dir: Path = args.docs.resolve()
    zh_dir: Path = (args.zh or (docs_dir / "zhCN")).resolve()
    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    terms = load_terms(args.terms)
    auditor = TermAuditor(terms)
    codes = build_code_set(args.excel)
    rune_map = build_rune_map(args.strings)

    rows: list[list] = []
    counts: Counter[tuple[str, str]] = Counter()

    def add(file: str, line: int, code: str, severity: str, detail: str, en: str = "", zh: str = "") -> None:
        rows.append([file, line, code, severity, detail, clip(en), clip(zh)])
        counts[(code, severity)] += 1

    en_files = sorted(p for p in docs_dir.iterdir() if p.is_file() and p.suffix.lower() in (".html", ".htm"))
    zh_files = sorted(p for p in zh_dir.iterdir() if p.is_file() and p.suffix.lower() in (".html", ".htm"))
    en_names = {p.name for p in en_files}
    zh_names = {p.name for p in zh_files}
    for name in sorted(en_names - zh_names):
        add(name, 0, "missing_zh_file", "error", "英文 docs 存在但 zhCN 缺失")
    for name in sorted(zh_names - en_names):
        add(name, 0, "extra_zh_file", "warning", "zhCN 存在但英文 docs 缺失")

    ids_cache: dict[Path, set[str]] = {}

    def get_ids(path: Path) -> set[str]:
        if path not in ids_cache:
            ids_cache[path] = parse_page(path).ids
        return ids_cache[path]

    for en_path in en_files:
        zh_path = zh_dir / en_path.name
        if not zh_path.exists():
            continue
        text, issues = read_bytes_checked(zh_path)
        for code, severity, detail in issues:
            add(zh_path.name, 0, code, severity, detail)
        if text is None:
            continue

        en_parser = parse_page(en_path)
        zh_parser = parse_page(zh_path)

        tag_diff = format_counter_diff(en_parser.tags, zh_parser.tags)
        if tag_diff or en_parser.br_count != zh_parser.br_count:
            add(
                zh_path.name,
                0,
                "structure_drift",
                "error",
                f"标签计数差异 {tag_diff or '无'}；br {en_parser.br_count} vs {zh_parser.br_count}",
            )
        content_ok = True
        if len(en_parser.nodes) != len(zh_parser.nodes):
            add(
                zh_path.name,
                0,
                "text_block_drift",
                "error",
                f"块级文本数不一致: 英文 {len(en_parser.nodes)} 中文 {len(zh_parser.nodes)}",
            )
            content_ok = False
        elif en_parser.signatures != zh_parser.signatures:
            first = next(
                index
                for index, (en_sig, zh_sig) in enumerate(
                    zip(en_parser.signatures, zh_parser.signatures)
                )
                if en_sig != zh_sig
            )
            en_sig = en_parser.signatures[first]
            zh_sig = zh_parser.signatures[first]
            add(
                zh_path.name,
                zh_parser.nodes[first][0],
                "block_signature_drift",
                "warning",
                f"块 {first + 1} 内标签序列不一致: 英文 {'/'.join(en_sig) or '无'} 中文 {'/'.join(zh_sig) or '无'}",
                en_parser.nodes[first][1],
                zh_parser.nodes[first][1],
            )
            content_ok = False
        if not content_ok:
            add(
                zh_path.name,
                0,
                "content_audit_skipped",
                "warning",
                "块级文本数或块内标签序列不一致，跳过逐块术语/未译/数字审计",
            )

        # 本地链接与锚点
        for tag, attr, value, line in zh_parser.links:
            parts = urlsplit(value)
            if parts.scheme or parts.netloc:
                continue
            if value.startswith("#"):
                continue
            path_part = unquote(parts.path)
            if not path_part:
                continue
            target = (zh_path.parent / path_part).resolve()
            if not target.exists():
                add(
                    zh_path.name,
                    line,
                    "link_target_missing",
                    "warning",
                    f"本地目标不存在: <{tag} {attr}={value!r}>",
                )
                continue
            if parts.fragment and target.suffix.lower() in (".html", ".htm"):
                target_ids = get_ids(target)
                if parts.fragment not in target_ids:
                    add(
                        zh_path.name,
                        line,
                        "link_anchor_missing",
                        "warning",
                        f"锚点不存在: {target.name}#{parts.fragment}",
                    )

        en_text_raw = en_path.read_text(encoding="utf-8-sig", errors="replace")
        en_assets = inline_asset_blocks(en_text_raw)
        zh_assets = inline_asset_blocks(text)
        if len(en_assets) != len(zh_assets):
            add(
                zh_path.name,
                0,
                "inline_asset_count_drift",
                "warning",
                f"内联脚本/样式块数量不一致: 英文 {len(en_assets)} 中文 {len(zh_assets)}",
            )
        else:
            for (en_kind, en_body, _en_line), (zh_kind, zh_body, zh_line) in zip(en_assets, zh_assets):
                if en_kind != zh_kind:
                    add(
                        zh_path.name,
                        zh_line,
                        "inline_asset_drift",
                        "warning",
                        f"内联资源类型不一致: 英文 {en_kind} 中文 {zh_kind}",
                        en_body,
                        zh_body,
                    )
                    continue
                # drop-finder 的物品名称与 UI 数据为本地化内容，由 DF_NAMES/DF_UI 审计单独检查。
                if "window.DF_NAMES" in en_body or "window.DF_UI" in en_body:
                    continue
                if normalize_inline_asset(en_body) != normalize_inline_asset(zh_body):
                    add(
                        zh_path.name,
                        zh_line,
                        "inline_asset_drift",
                        "warning",
                        f"内联 {en_kind} 内容不一致",
                        en_body,
                        zh_body,
                    )

        en_refs = reference_counter(en_parser, en_path, docs_dir)
        zh_refs = reference_counter(zh_parser, zh_path, docs_dir)
        en_only_refs = en_refs - zh_refs
        zh_only_refs = zh_refs - en_refs
        if en_only_refs or zh_only_refs:
            add(
                zh_path.name,
                0,
                "reference_drift",
                "warning",
                clip(format_reference_diff(en_only_refs, zh_only_refs), 360),
            )

        # 可见属性未译
        for attr, value, line in zh_parser.attrs:
            if (
                not has_cjk(value)
                and re.search(r"[A-Za-z]{2,}", value)
                and not is_whitelisted_english(value, codes)
            ):
                add(
                    zh_path.name,
                    line,
                    "untranslated_attr",
                    "warning",
                    f"属性 {attr} 未译",
                    value,
                    value,
                )
        audit_text_attrs(en_parser, zh_parser, zh_path.name, auditor, add)

        # 逐块术语、符文、未译与数字
        if content_ok:
            for (_, en_text), (zh_line, zh_text), (_, en_token), (_, zh_token) in zip(
                en_parser.nodes,
                zh_parser.nodes,
                en_parser.token_nodes,
                zh_parser.token_nodes,
            ):
                for term, old in auditor.hits(en_text, zh_text):
                    add(
                        zh_path.name,
                        zh_line,
                        "old_term",
                        "warning",
                        f"术语 {term['enUS']} → {term['zhCN']}（旧译 {old}）",
                        en_text,
                        zh_text,
                    )
                for name, expected in find_rune_names(en_text, zh_text, rune_map):
                    add(
                        zh_path.name,
                        zh_line,
                        "rune_name",
                        "warning",
                        f"符文 {name} 应为 {expected}",
                        en_text,
                        zh_text,
                    )
                if (
                    not has_cjk(zh_text)
                    and re.search(r"[A-Za-z]{2,}", zh_text)
                    and not is_whitelisted_english(zh_text, codes)
                ):
                    add(
                        zh_path.name,
                        zh_line,
                        "untranslated_english",
                        "warning",
                        "块级文本疑似未译",
                        en_text,
                        zh_text,
                    )
                en_numbers = numeric_tokens(en_token)
                zh_numbers = numeric_tokens(zh_token)
                if en_numbers != zh_numbers:
                    add(
                        zh_path.name,
                        zh_line,
                        "number_mismatch",
                        "warning",
                        f"数字差异: {format_counter_diff(en_numbers, zh_numbers)}",
                        en_text,
                        zh_text,
                    )
                en_placeholders = Counter(PLACEHOLDER_RE.findall(en_text))
                zh_placeholders = Counter(PLACEHOLDER_RE.findall(zh_text))
                if en_placeholders != zh_placeholders:
                    add(
                        zh_path.name,
                        zh_line,
                        "placeholder_mismatch",
                        "error",
                        f"占位符不一致: {format_counter_diff(en_placeholders, zh_placeholders)}",
                        en_text,
                        zh_text,
                    )

        if zh_path.name == "drop-finder.html":
            en_text = en_path.read_text(encoding="utf-8-sig", errors="replace")
            audit_drop_finder(
                en_text,
                text,
                codes,
                auditor,
                lambda line, code, severity, detail, en="", zh="": add(
                    zh_path.name, line, code, severity, detail, en, zh
                ),
            )

    report_path = out_dir / "docs-check.csv"
    with report_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["file", "line", "code", "severity", "detail", "enUS", "zhCN"])
        writer.writerows(rows)

    summary_path = out_dir / "docs-summary.csv"
    with summary_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["code", "severity", "count"])
        for (code, severity), count in sorted(counts.items()):
            writer.writerow([code, severity, count])

    errors = sum(count for (_, sev), count in counts.items() if sev == "error")
    warnings = sum(count for (_, sev), count in counts.items() if sev == "warning")
    print(f"docs 审计：error {errors} / warning {warnings}；报告 {report_path}")
    for (code, severity), count in sorted(counts.items()):
        print(f"  {severity:7s} {code:28s} {count}")

    if args.write_baseline:
        baseline_rows = [file_meta(path, "docs-en") for path in en_files]
        baseline_rows += [file_meta(path, "docs-zh") for path in zh_files]
        write_baseline_csv(args.write_baseline, baseline_rows)
        print(f"文件基线：{args.write_baseline}")

    if args.strict and errors:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
