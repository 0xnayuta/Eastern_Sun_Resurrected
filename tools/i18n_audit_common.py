#!/usr/bin/env python3
"""docs/zhCN 与 ESR wiki 简中审计脚本共用的术语加载、白名单与文本工具。

本模块只做只读解析，不修改任何目标文件。
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DEFAULT_TERMS = REPO / "i18n" / "docs-terms.csv"
DEFAULT_STRINGS = REPO / "Eastern_Sun_Resurrected.mpq" / "data" / "local" / "lng" / "strings"
DEFAULT_EXCEL = REPO / "Eastern_Sun_Resurrected.mpq" / "data" / "global" / "excel"

# 语言切换器、项目名与内部字段名不视为未译。
LANG_NAMES = {
    "english",
    "deutsch",
    "español (españa)",
    "français",
    "italiano",
    "polski",
    "español (latinoamérica)",
    "português (brasil)",
    "русский",
    "日本語",
    "한국어",
    "简体中文",
    "繁體中文",
}

WHITELIST_EXACT = {
    "eastern sun resurrected",
    "diablo ii",
    "diablo ii: resurrected",
    "esr",
    "d2r",
    "discord",
    "github",
    "youtube",
    "twitch",
    "1or2handed",
    "a-z",
    "+tp",
    "+id",
}

FILE_RE = re.compile(r"\.(?:txt|json|js|html?|css|png|webp|jpe?g|svg|woff2?|mp4|ico)\b", re.I)
MATH_RE = re.compile(r"[×÷=]|^/players \d+$|^(?:ceil|floor)\(", re.I)
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
COLOR_RE = re.compile(r"ÿc[0-9a-zA-Z;:@]")
INTERNAL_CODE_RE = re.compile(r"[a-z0-9+\-_/]{1,8}")


def load_terms(path: Path = DEFAULT_TERMS) -> list[dict]:
    """读取 docs-terms.csv 并编译正则。"""
    terms: list[dict] = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            en = (row.get("enUS") or "").strip()
            zh = (row.get("zhCN") or "").strip()
            old = (row.get("old_zhCN") or "").strip()
            en_pat = (row.get("en_regex") or "").strip() or (re.escape(en) if en else "")
            ex_pat = (row.get("en_exclude") or "").strip()
            if not en or not zh:
                continue
            terms.append(
                {
                    "enUS": en,
                    "zhCN": zh,
                    "old": old,
                    "en_re": re.compile(en_pat, re.I) if en_pat else None,
                    "old_re": re.compile(old) if old else None,
                    "exclude_re": re.compile(ex_pat, re.I) if ex_pat else None,
                    "status": (row.get("status") or "").strip(),
                    "note": (row.get("note") or "").strip(),
                }
            )
    return terms


class TermAuditor:
    """按英文上下文匹配术语，再检查中文旧译。

    合并为一个主正则，避免对每个文本块逐条执行全部术语正则。
    """

    def __init__(self, terms: list[dict]):
        # 仅审计 locked 且同时具备英文上下文与旧译正则的行。
        active = [t for t in terms if t["status"] == "locked" and t["old_re"] and t["en_re"]]
        # 长模式优先，避免 Charm 抢先匹配 Charm Inventory。
        self.terms = sorted(active, key=lambda t: len(t["en_re"].pattern), reverse=True)
        parts = [f"(?P<t{i}>{t['en_re'].pattern})" for i, t in enumerate(self.terms)]
        self.master = re.compile("|".join(parts), re.I) if parts else None

    def hits(self, en_text: str, zh_text: str) -> list[tuple[dict, str]]:
        """返回 [(术语行, 命中的旧译文本)]；同一块同一术语只报一次。"""
        if not self.master or not en_text or not zh_text:
            return []
        found: list[tuple[dict, str]] = []
        seen: set[int] = set()
        for match in self.master.finditer(en_text):
            name = match.lastgroup
            if not name or not name.startswith("t"):
                continue
            idx = int(name[1:])
            if idx in seen:
                continue
            seen.add(idx)
            term = self.terms[idx]
            if term["exclude_re"] and term["exclude_re"].search(en_text):
                continue
            old_match = term["old_re"].search(zh_text)
            if old_match:
                found.append((term, old_match.group(0)))
        return found


def has_cjk(text: str) -> bool:
    return bool(CJK_RE.search(text))


def _excel_rows(path: Path):
    if not path.exists():
        return
    with path.open(encoding="utf-8-sig", errors="replace", newline="") as f:
        reader = csv.reader(f, delimiter="\t")
        try:
            header = next(reader)
        except StopIteration:
            return
        cols = {name.strip().lower(): i for i, name in enumerate(header)}
        for row in reader:
            yield cols, row


def build_code_set(excel_dir: Path = DEFAULT_EXCEL) -> set[str]:
    """收集数据表物品代码，用于排除纯代码文本。

    来源：itemtypes 的 Code/Equiv1/Equiv2，armor/weapons/misc 的
    code/normcode/ubercode/ultracode，以及 magicprefix/magicsuffix 的
    itype/etype 列（含 voib 等类型代码）。
    """
    codes: set[str] = set()

    def add(path: Path, names: tuple[str, ...]) -> None:
        for cols, row in _excel_rows(path):
            for name in names:
                idx = cols.get(name)
                if idx is None or idx >= len(row):
                    continue
                value = row[idx].strip()
                if value:
                    codes.add(value.lower())

    add(excel_dir / "itemtypes.txt", ("code", "equiv1", "equiv2"))
    for name in ("armor.txt", "weapons.txt", "misc.txt"):
        add(excel_dir / name, ("code", "normcode", "ubercode", "ultracode"))
    for name in ("magicprefix.txt", "magicsuffix.txt"):
        add(
            excel_dir / name,
            tuple(f"itype{i}" for i in range(1, 8)) + tuple(f"etype{i}" for i in range(1, 6)),
        )
    return codes


def is_code_text(text: str, codes: set[str]) -> bool:
    tokens = [t for t in re.split(r"[\s,/]+", text.strip().lower()) if t]
    return bool(tokens) and all(t in codes for t in tokens)


def is_whitelisted_english(text: str, codes: set[str]) -> bool:
    """判断纯英文文本是否属于允许保留英文的白名单。"""
    t = text.strip()
    if not t:
        return True
    low = t.lower()
    if low in LANG_NAMES or low in WHITELIST_EXACT:
        return True
    if FILE_RE.search(t) and len(t) <= 80:
        return True
    if MATH_RE.search(t):
        return True
    if is_code_text(t, codes):
        return True
    if INTERNAL_CODE_RE.fullmatch(t):
        return True
    # 数据表内部键：全小写长串或驼峰式内部标识。
    if re.fullmatch(r"[a-z][a-z0-9_]{11,}", t):
        return True
    if re.fullmatch(r"[A-Z]?[a-z]+(?:[A-Z][a-z]+)+", t):
        return True
    if re.fullmatch(r"[\d\s%+\-./()]+", t):
        return True
    return False


def build_rune_map(strings_dir: Path = DEFAULT_STRINGS) -> dict[str, set[str]]:
    """从 item-runes.json 构建英文符文名到中文名的映射（去颜色码）。

    同名多译（如东日 Ko 与原版 Ko）保留多个候选，调用方无法区分时跳过。
    """
    import json

    path = strings_dir / "item-runes.json"
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    result: dict[str, set[str]] = {}
    for entry in data:
        en = COLOR_RE.sub("", entry.get("enUS") or "").strip()
        zh = COLOR_RE.sub("", entry.get("zhCN") or "").strip()
        if not en or not zh or not en.endswith(" Rune"):
            continue
        result.setdefault(en, set()).add(zh)
    return result


def find_rune_names(en_text: str, zh_text: str, rune_map: dict[str, set[str]]) -> list[tuple[str, str]]:
    """找出英文文本中的符文名并核对中文文本是否包含期望写法；歧义名跳过。"""
    found: list[tuple[str, str]] = []
    if not en_text or " Rune" not in en_text:
        return found
    for match in re.finditer(r"\b([A-Za-z]+) Rune\b", en_text):
        name = f"{match.group(1)} Rune"
        targets = rune_map.get(name)
        if not targets or len(targets) != 1:
            continue
        expected = next(iter(targets))
        if expected not in zh_text:
            found.append((name, expected))
    return found


def clip(text: str, limit: int = 240) -> str:
    """压缩空白、替换控制分隔符并截断，避免报告 CSV 过大。"""
    cleaned = text.replace("\x1e", " / ").replace("\x1f", " | ").replace("\t", " | ")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if len(cleaned) > limit:
        cleaned = cleaned[: limit - 1] + "…"
    return cleaned
