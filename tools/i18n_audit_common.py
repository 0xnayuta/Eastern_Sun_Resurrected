#!/usr/bin/env python3
"""docs/zhCN 与 ESR wiki 简中审计脚本共用的术语加载、白名单与文本工具。

本模块只做只读解析，不修改任何目标文件。
"""

from __future__ import annotations

import csv
import hashlib
import re
from collections import Counter
from decimal import Decimal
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
    # wiki-data 布局指令，不是待翻译文本。
    "split",
    "splitflip",
    "sortable",
    "socketsort",
    "fiveacross",
    "rowsort",
    "wide",
}

FILE_RE = re.compile(r"\.(?:txt|json|js|html?|css|png|webp|jpe?g|svg|woff2?|mp4|ico)\b", re.I)
MATH_RE = re.compile(r"[×÷=]|^/players \d+$|^(?:ceil|floor)\(", re.I)
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
COLOR_RE = re.compile(r"ÿc[0-9a-zA-Z;:@]")
INTERNAL_CODE_RE = re.compile(r"[a-z0-9+\-_/]{1,8}")
NUMERIC_RE = re.compile(r"(?<![A-Za-z0-9])\d+(?:[.,]\d+)*(?:-\d+(?:[.,]\d+)*)?%?(?![A-Za-z0-9])")
CN_ACT_DIGITS = str.maketrans("一二三四五", "12345")
PLACEHOLDER_RE = re.compile(r"\{[0-9]+\}|%%|%[0-9$+\-.]*[sdif]")


def load_terms(path: Path = DEFAULT_TERMS) -> list[dict]:
    """读取 docs-terms.csv 并编译正则。"""
    terms: list[dict] = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            en = (row.get("enUS") or "").strip()
            zh = (row.get("zhCN") or "").strip()
            old = (row.get("old_zhCN") or "").strip()
            # 无显式 en_regex 的条目按完整词匹配，避免 Hood 命中 hooded 之类的子串。
            en_pat = (row.get("en_regex") or "").strip()
            if not en_pat and en:
                en_pat = rf"(?<![A-Za-z0-9]){re.escape(en)}(?![A-Za-z])"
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
        # 其他术语的规范中文；用于识别“甲术语的旧译恰好是乙术语的规范译名”的混合上下文。
        # 包含未启用旧译审计的术语（如 Craft=合成），避免把同块的正常 Craft 译名误判为 Transmute 旧译。
        self.other_correct = frozenset(t["zhCN"] for t in terms if t.get("zhCN"))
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
                old_text = old_match.group(0)
                # Charm 的旧译“护符”同时是 Amulet 的规范译名，“护符”出现在
                # 含 Amulet 的混合块中时不能据此判定 Charm 仍为旧译；本块已出现
                # 本术语的规范译名（如“神符”）时跳过该旧译匹配。
                if (
                    old_text != term["zhCN"]
                    and term["zhCN"] in zh_text
                    and old_text in self.other_correct
                ):
                    continue
                found.append((term, old_text))
        return found


def has_cjk(text: str) -> bool:
    return bool(CJK_RE.search(text))


def numeric_tokens(text: str) -> Counter:
    """提取可比较的数字 token。

    数字前后的字母边界用于排除 1H/2H 这类类型代码；区间符号（to/到/至/~）
    统一为减号；千分位逗号与三位分组点号去除，避免 5,000 与 5000 误报。
    秒单位前的空格只影响 token 边界，不改变文本本身。
    千/万/百万/十亿等单位统一换算为十进制数值，避免 10k 与 10 万、2 million 与 200 万误报。
    """
    # LoD 符文编号前缀（如 1# El 艾尔符文）属于名称，不参与属性数字比对。
    normalized = re.sub(r"(?<![A-Za-z0-9])\d{1,2}#\s+(?=[A-Za-z])", "", text)
    # 官方 Act 序数用中文数字（第一幕–第五幕），与英文 Act 1–5 归一后比较。
    normalized = re.sub(
        r"第([一二三四五](?:、[一二三四五])*)幕",
        lambda m: "第" + m.group(1).translate(CN_ACT_DIGITS) + "幕",
        normalized,
    )

    def expand_unit(match: re.Match) -> str:
        number, unit = match.group(1), match.group(2).lower()
        multiplier = {
            "k": Decimal(1000),
            "million": Decimal(1000000),
            "billion": Decimal(1000000000),
            "万": Decimal(10000),
            "百万": Decimal(1000000),
            "亿": Decimal(100000000),
        }[unit]
        value = Decimal(number) * multiplier
        formatted = format(value, "f")
        if "." in formatted:
            formatted = formatted.rstrip("0").rstrip(".")
        return formatted

    normalized = re.sub(
        r"(?<![A-Za-z0-9])(\d+(?:\.\d+)?)\s*(百万|万|亿|k(?![A-Za-z])|million\b|billion\b)",
        expand_unit,
        normalized,
        flags=re.I,
    )
    normalized = re.sub(r"(?<=\d)\s*(?:to|到|至|[~～–—])\s*(?=\d)", "-", normalized, flags=re.I)
    normalized = re.sub(r"(?<=\d)(s|sec|seconds?)\b", r" \1", normalized)
    normalized = re.sub(r"(?<=\d),(?=\d{3}(?:\D|$))", "", normalized)
    normalized = re.sub(r"(?<=\d)\.(?=\d{3}(?:\D|$))", "", normalized)
    return Counter(NUMERIC_RE.findall(normalized))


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
    tokens = [
        token
        for token in (part.strip("▲▼") for part in re.split(r"[\s,/]+", text.strip().lower()))
        if token
    ]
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


def file_meta(path: Path, scope: str) -> dict:
    """生成文件基线：字节数、行数、sha256、BOM/CRLF/末尾换行。"""
    raw = path.read_bytes()
    line_count = raw.count(b"\n")
    if raw and not raw.endswith(b"\n"):
        line_count += 1
    try:
        rel_path = path.resolve().relative_to(REPO).as_posix()
    except ValueError:
        rel_path = str(path.resolve())
    return {
        "scope": scope,
        "path": rel_path,
        "bytes": len(raw),
        "lines": line_count,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "bom": "yes" if raw.startswith(b"\xef\xbb\xbf") else "no",
        "crlf": "yes" if b"\r\n" in raw else "no",
        "trailing_newline": "yes" if raw.endswith(b"\n") else "no",
    }


def write_baseline_csv(path: Path, rows: list[dict]) -> None:
    """写入稳定的文件基线 CSV（LF、无 BOM），供分批回归比对。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["scope", "path", "bytes", "lines", "sha256", "bom", "crlf", "trailing_newline"]
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def clip(text: str, limit: int = 240) -> str:
    """压缩空白、替换控制分隔符并截断，避免报告 CSV 过大。"""
    cleaned = text.replace("\x1e", " / ").replace("\x1f", " | ").replace("\t", " | ")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if len(cleaned) > limit:
        cleaned = cleaned[: limit - 1] + "…"
    return cleaned
