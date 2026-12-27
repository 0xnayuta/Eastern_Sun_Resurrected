#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate material-upgrade plugin strings into the mod's string files.

The material-upgrade plugin (d2rloader_plugins/plugins/material-upgrade) shows
tooltip lines such as "Shift + Left Click to Make 1 Flawed Amethyst (Uses 3)".
Its TextForKey() looks up ``d2r:<Key>`` first, i.e. the mod's own string files,
and only then falls back to its built-in strings.json. So the mod can reword
every line, and name every material, by adding entries with the same Key to a
string file the game loads (ESR uses item-modifiers.json; the file name is
fixed by the game, custom names are not loaded).

Source of truth for the Key -> result item mapping is the plugin config
``d2rloader/config/celestialrayone.material-upgrade.toml``. Every ``strings``
entry gives the Key used for one item; the text of that Key is the name of
the item it turns into (next item in a [[chain]], previous item in a
[[downgrade]]). Item names come from the mod's own string files, so the
overlay stays aligned with item-runes.json / item-gems.json / item-names.json.

Template texts and the non-zhCN languages are copied from the plugin's built-in
strings.json so other languages keep their current behaviour; only zhCN is
rewritten to the project style (full-width punctuation, space between number
and CJK, "Ctrl + 左键点击 动作").

Usage:
    python tools/i18n_plugin_strings.py [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STRINGS = ROOT / "Eastern_Sun_Resurrected.mpq/data/local/lng/strings"
TOML = ROOT / "d2rloader/config/celestialrayone.material-upgrade.toml"
TARGET = STRINGS / "item-modifiers.json"
PLUGIN_STRINGS = Path(
    "G:/source/repos/d2rloader_plugins/plugins/material-upgrade/strings.json"
)

COLOR = re.compile(r"ÿc[0-9a-zA-Z;:@]")

# 9 tooltip templates: enUS is the plugin original, zhCN follows the project
# style. {made} {result} {used} {need} {have} {combo} are filled by the plugin.
TEMPLATES: dict[str, tuple[str, str]] = {
    "MaterialUpgradeMakeOne": (
        "Shift + Left Click to Make {made} {result} (Uses {used})",
        "Shift + 左键点击 制作 {made} 个 {result}（消耗 {used} 个）",
    ),
    "MaterialUpgradeMakeAll": (
        "Shift + Right Click to Make {made} {result} (Uses {used})",
        "Shift + 右键点击 制作 {made} 个 {result}（消耗 {used} 个）",
    ),
    "MaterialUpgradeNotEnough": (
        "Shift + Left Click to Make {made} {result} (Needs {need}, Have {have})",
        "Shift + 左键点击 制作 {made} 个 {result}（需要 {need} 个，拥有 {have} 个）",
    ),
    "MaterialUpgradeHoldMake": (
        " (Hold to Make {made} {result})",
        "（长按制作 {made} 个 {result}）",
    ),
    "MaterialUpgradeHoldNotEnough": (
        " (Hold to Make {made} {result}: Needs {need}, Have {have})",
        "（长按制作 {made} 个 {result}：需要 {need} 个，拥有 {have} 个）",
    ),
    "MaterialUpgradeDowngradeOne": (
        "Alt + Left Click to Make {made} {result} (Uses {used})",
        "Alt + 左键点击 制作 {made} 个 {result}（消耗 {used} 个）",
    ),
    "MaterialUpgradeDowngradeAll": (
        "Alt + Right Click to Make {made} {result} (Uses {used})",
        "Alt + 右键点击 制作 {made} 个 {result}（消耗 {used} 个）",
    ),
    "MaterialUpgradeDowngradeNotEnough": (
        "Alt + Left Click to Make {made} {result} (Needs {need}, Have {have})",
        "Alt + 左键点击 制作 {made} 个 {result}（需要 {need} 个，拥有 {have} 个）",
    ),
    "MaterialUpgradeMoveToBelt": (
        "{combo} to Move to Belt",
        "{combo} 移至腰带",
    ),
}

# Languages copied from the plugin strings.json, in the output order.
OTHER_LANGS = [
    "zhTW", "deDE", "esES", "esMX", "frFR", "itIT",
    "koKR", "plPL", "jaJP", "ptBR", "ruRU",
]


def load_mod_strings() -> tuple[dict[str, str], dict[str, str], set[int]]:
    """Return Key -> enUS, Key -> zhCN and every id used by the mod."""
    en: dict[str, str] = {}
    zh: dict[str, str] = {}
    ids: set[int] = set()
    # chinese-overlay.json carries stale legacy Keys (e.g. sku/skf as
    # "Quartz") and must not shadow the dedicated files.
    paths = sorted(STRINGS.glob("*.json"))
    paths.sort(key=lambda p: p.name == "chinese-overlay.json")
    for path in paths:
        for entry in json.loads(path.read_text(encoding="utf-8-sig")):
            if isinstance(entry.get("id"), int):
                ids.add(entry["id"])
            key = entry.get("Key")
            if not key:
                continue
            if entry.get("enUS"):
                en.setdefault(key, COLOR.sub("", entry["enUS"]).strip())
            if entry.get("zhCN"):
                zh.setdefault(key, COLOR.sub("", entry["zhCN"]).strip())
    return en, zh, ids


def result_names(cfg: dict, en: dict[str, str], zh: dict[str, str]) -> dict[str, tuple[str, str]]:
    """Map every MaterialUpgrade_/MaterialDowngrade_ Key to the result item name."""
    out: dict[str, tuple[str, str]] = {}
    for kind in ("chain", "downgrade"):
        for block in cfg.get(kind, []):
            items = block.get("items", [])
            for pair in block.get("strings", []):
                item, key = pair["item"], pair["key"]
                if not key.startswith("MaterialUpgrade_") and not key.startswith("MaterialDowngrade_"):
                    # 6 Pack chains reuse the 6 Pack's own Key (e.g. "6gv"),
                    # which already exists in item-gems.json.
                    continue
                if item not in items:
                    raise SystemExit(f"{key}: item {item} not in chain {block.get('name')}")
                idx = items.index(item)
                # toml 的 items 即转换顺序（upgrade 升序、downgrade 降序），
                # 结果一律是下一项；末项无结果，不得出现在 strings 中。
                if idx + 1 >= len(items):
                    raise SystemExit(
                        f"{key}: item {item} is the last of {block.get('name')} and has no result"
                    )
                nxt = items[idx + 1]
                if nxt not in zh:
                    raise SystemExit(f"{key}: result item {nxt} has no zhCN in mod strings")
                name = (en.get(nxt, ""), zh[nxt])
                if key in out and out[key][1] != name[1]:
                    raise SystemExit(
                        f"{key}: conflicting result names {out[key][1]!r} vs {name[1]!r}"
                    )
                out[key] = name
    return out


def build_entries(
    cfg: dict,
    en: dict[str, str],
    zh: dict[str, str],
    ids: set[int],
    plugin: dict[str, dict],
) -> list[dict]:
    names = result_names(cfg, en, zh)
    keys = sorted(set(names) | set(TEMPLATES))
    start = max(ids) + 1 if ids else 60000
    entries: list[dict] = []
    for offset, key in enumerate(keys):
        if key in TEMPLATES:
            en_text, zh_text = TEMPLATES[key]
        else:
            en_text, zh_text = names[key]
        entry: dict = {"id": start + offset, "Key": key, "enUS": en_text}
        src = plugin.get(key, {})
        for lang in OTHER_LANGS:
            if src.get(lang):
                entry[lang] = src[lang]
        entry["zhCN"] = zh_text
        entries.append(entry)
    return entries


def format_entries(entries: list[dict]) -> str:
    chunks = []
    for entry in entries:
        chunks.append(json.dumps(entry, ensure_ascii=False, indent=4))
    # Each chunk already has 4-space indentation? json.dumps starts at column 0.
    lines = []
    for chunk in chunks:
        lines.append("    " + chunk.replace("\n", "\n    "))
    return ",\n".join(lines), "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--plugin-strings", type=Path, default=PLUGIN_STRINGS)
    args = ap.parse_args()

    cfg = tomllib.loads(TOML.read_text(encoding="utf-8"))
    en, zh, ids = load_mod_strings()
    plugin = {}
    if args.plugin_strings.exists():
        plugin = {
            e["Key"]: e
            for e in json.loads(args.plugin_strings.read_text(encoding="utf-8-sig"))
        }
    names = result_names(cfg, en, zh)
    keys = sorted(set(names) | set(TEMPLATES))

    # Re-runnable: entries written by an earlier run are replaced, not duplicated.
    target = json.loads(TARGET.read_text(encoding="utf-8-sig"))
    replaced = [e for e in target if e.get("Key") in keys]
    kept = [e for e in target if e.get("Key") not in keys]
    dropped_ids = {e["id"] for e in replaced if isinstance(e.get("id"), int)}
    entries = build_entries(cfg, en, zh, ids - dropped_ids, plugin)
    entries = kept + entries

    text = json.dumps(entries, ensure_ascii=False, indent=4) + "\n"

    gen = len(entries) - len(kept)
    print(f"entries: {len(entries)} (generated {gen}, replaced {len(replaced)}, kept {len(kept)})")
    print(f"id range: {entries[-gen]['id']}..{entries[-1]['id']}")
    if args.dry_run:
        for e in entries[len(kept):len(kept) + 3] + entries[-3:]:
            print(" ", e["Key"], "=>", e["zhCN"], "|", e["enUS"])
        return 0

    TARGET.write_text(text, encoding="utf-8-sig", newline="\n")
    print(f"written: {TARGET}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
