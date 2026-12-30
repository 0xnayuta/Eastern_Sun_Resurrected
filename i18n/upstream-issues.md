# 上游数据与文本引用遗留项

记录日期：2026-12-27；Phase 4 复核：2026-12-29；3.4.02 合并后复核：2026-12-30
检查对象：`Eastern_Sun_Resurrected.mpq/data/global/excel/*.txt` 与 `Eastern_Sun_Resurrected.mpq/data/local/lng/strings/*.json`  
官方基线：`i18n/official/3.4.95041/`

本文件只记录上游数据表与字符串表之间的引用关系，不修改数据表、`enUS` 或其他语言。游戏内文本仍以当前 `strings/*.json` 的 `zhCN` 为准。历史已完成项与 3.4.02 合并摘要见 `i18n/completed.md`。

复现方式：

```bash
python tools/i18n_data_audit.py
```

输出 `i18n/reports/data-audit.csv`，列：

`file,field,row_key,value_key,status,official_file,official_enUS,official_zhCN,context,detail`

当前审计共发现 **184 条缺失引用**（`missing` 178，`official_only` 6）。此前 4 项 `official_only`（`d33`、`ColossalSummit`、`ModStrMagMastery`、`StrSkillManaCostPerSecond`）已按官方基线补齐，见第 2 节。2026-12-29 Phase 4 复核与 2026-12-30 合并 3.4.02 后复跑 `python tools/i18n_data_audit.py`，结果均为 184 条（`missing` 178、`official_only` 6）；职业名、标点与 3.4.02 文本层修正不改变数据表引用。

| 数据表 | 字段 | 状态 | 行数 | 唯一 Key |
|---|---|---|---:|---:|
| `misc.txt` | `namestr` | `missing` | 95 | 44 |
| `misc.txt` | `spelldescstr` | `missing` | 3 | 2 |
| `itemstatcost.txt` | `descstrpos` / `descstrneg` | `missing` | 4 | 2 |
| `skilldesc.txt` | `str short` / `str long` | `missing` | 2 | 1 |
| `skilldesc.txt` | `desctexta3` | `missing` | 2 | 1 |
| `uniqueitems.txt` | `index` | `missing` | 2 | 2 |
| `uniqueitems.txt` | `index` | `official_only` | 6 | 6 |
| `setitems.txt` | `index` | `missing` | 3 | 3 |
| `monstats.txt` | `NameStr` | `missing` | 5 | 5 |
| `monstats.txt` | `DescStr` | `missing` | 18 | 11 |
| `magicsuffix.txt` | `Name` | `missing` | 2 | 2 |
| `automagic.txt` | `Name` | `missing` | 20 | 3 |
| `pettype.txt` | `name` | `missing` | 5 | 5 |
| `objects.txt` | `Name` | `missing` | 17 | 17 |

## 1. 已知项：`cm7` / `Damage Augmenter`

用户已确认本项是上游数据命名遗留，文本层保持现状：

| 位置 | 内容 |
|---|---|
| `misc.txt` | `code=cm7`，`name=Damage Augmenter`，`namestr=cm7`，`type=xcha`（`Extra Charm`），`spelldescstr=dmgaugdesc`，`spawnable=1` |
| `item-names.json` Key `cm7` | `enUS=ÿc2Large Charm`，`zhCN=ÿc2大型神符`（保持） |
| `item-names.json` Key `Damage Augmenter` | `enUS=ÿc@Character Augmenterÿc0`，`zhCN=ÿc@角色增强器ÿc0`（保持） |
| `uniqueitems.txt` | `index=Damage Augmenter`，`code=cm7`，`*ItemName=Large Charm` |
| `misc.txt` `cm7n` | `spawnable=0`，`namestr=cm7n`，`spelldescstr=dmgaugdesc`；`item-names.json` 无 `cm7n` |
| `spelldescstr=dmgaugdesc` | 在 ESR 与官方 `strings/*.json` 中均无此 Key |

结论：`cm7` 的 `zhCN` 与 `enUS` `Large Charm` 一致；`大型神符` 不改。`Damage Augmenter` 是内部唯一名，玩家看到的唯一名来自 `item-names` 的 `Character Augmenter`；内部名与显示名不一致属于上游数据遗留，记录但不单独改 `zhCN`。`dmgaugdesc` 缺失见下文。

## 2. 已补齐：原 `official_only` 的 4 个 Key

以下 4 项已从官方基线补回，当前不再出现在 `data-audit.csv` 中；新条目保留官方完整字段，仅 `StrSkillManaCostPerSecond` 按本项目标点/空格规范调整 `zhCN` 并登记 override。

| 文件 | Key | id | enUS | zhCN | 说明 |
|---|---|---:|---|---|---|
| `item-names.json` | `d33` | 2190 | `Decoy Gidbinn` | `赝品吉德宾` | 补回任务武器名称 |
| `levels.json` | `ColossalSummit` | 27867 | `Colossal Summit` | `巨像之巅` | 覆盖 `levels.txt` 与 `levelgroups.txt` |
| `item-modifiers.json` | `ModStrMagMastery` | 27678 | `%+d%% to Magic Skill Damage` | `%+d%% 魔法技能伤害` | 对应 `passive_mag_mastery` / `extra-mag` |
| `skills.json` | `StrSkillManaCostPerSecond` | 23025 | `Mana Cost: %d per second` | `法力消耗：每秒 %d 点` | `Bind Demon` 技能描述；与 `StrSkill34` 一致，已登记 override |

### 剩余 `official_only`（6 条）

| 数据表:字段 | Key | 数据行/上下文 | 官方简中 |
|---|---|---|---|
| `uniqueitems.txt:index` | `Cold Rupture` | `code=cm3`，`disabled=1` | `寒冰裂口` |
| `uniqueitems.txt:index` | `Flame Rift` | `code=cm3`，`disabled=1` | `火焰裂隙` |
| `uniqueitems.txt:index` | `Crack of the Heavens` | `code=cm3`，`disabled=1` | `天堂裂痕` |
| `uniqueitems.txt:index` | `Rotting Fissure` | `code=cm3`，`disabled=1` | `腐烂裂迹` |
| `uniqueitems.txt:index` | `Bone Break` | `code=cm3`，`disabled=1` | `白骨裂纹` |
| `uniqueitems.txt:index` | `Black Cleft` | `code=cm3`，`disabled=1` | `漆黑裂痕` |

这 6 个 `uniqueitems` 条目均为 `disabled=1`，ESR 当前不会由正常掉落出现；暂不为本分支单独补。

## 3. ESR 与官方均无 Key（`missing`，178 条）

### 3.1 属性描述（`itemstatcost.txt`）

| Key | 属性 | 状态 |
|---|---|---|
| `ModStr3u2` | `item_fear`（`descfunc=5`，正负描述同用） | 两字段各 1 行 |
| `ModStr3kSum` | `item_summskills`（`descfunc=1`，正负描述同用） | 两字段各 1 行 |

`item_fear` / `item_summskills` 在 `data/global/excel` 其他表中未发现引用，可能是未启用属性或插件属性；需上游确认后再补文案。

### 3.2 技能描述（`skilldesc.txt`）

| Key | 字段 | 技能 | 说明 |
|---|---|---|---|
| `lightningstrike3` | `str short`、`str long` | `Lightning Strike` | 技能存在且可学习，描述 Key 缺失，推测为上游 Key 遗漏/拼写问题 |
| `physicaldamagewhilewwdesc` | `desctexta3` | `Fire Whirlwind`、`Magic Whirlwind` | 两条自定义技能共用，缺少描述文本 |

### 3.3 `misc.txt` 的 `spelldescstr`

| Key | 数据行 | 状态 |
|---|---|---|
| `dmgaugdesc` | `cm7`（`spawnable=1`）、`cm7n`（`spawnable=0`） | 物品描述缺失 |
| `ascendancystonedesc` | `ast`（`Ascendancy Stone`，`spawnable=1`） | 物品描述缺失 |

`ascendancystonedesc` 在 `d2rloader` 插件文本和仓库 strings 中均未找到；`d2rloader/config/celestialrayone.ascendancies.toml` 使用自己的 `@d2r:` Key，不能替代该数据引用。

### 3.4 `misc.txt` 的 `namestr`

共 44 个唯一 Key、95 行。按 `spawnable` 分组：

**`spawnable=1`（优先确认是否玩家可见）：**

- `me1`–`me8`：`Magic Eraser`，`type=cube`
- `ek2`：`Elixir of Skill2`，`type=ques`

**`spawnable=0`（内部/合成中间物/旧数据）：**

- `00g`、`00h`、`00r`、`00t`：旧任务手部物品
- `me0`：`Magic Eraser`
- `cm7n`：`Damage Augmenter` 变体
- `can5`、`can6`：`Secret Tome 1` / `Secret Tome 2`（多行共用）
- `md0`、`md2`、`md4`：`Commander's Medallion 1–3` 及带孔变体
- `rib`：`Commander's Ribbon`
- `tkz`：`Tokenizer`
- `6*` 系列 22 个：`699j`、`6brz`、`6ddd`、`6ear`、`6eyz`、`6flg`、`6fng`、`6hrn`、`6hrt`、`6jaw`、`6map`、`6ppp`、`6qll`、`6qqq`、`6rvl`、`6scz`、`6sdo`、`6sol`、`6spe`、`6tal`、`6yyy`、`6zzz`（类型 `or6p`，名称均为 `... (6 Pack)`；若合成输出会显示，需补译）

### 3.5 怪物名称与描述（`monstats.txt`）

`NameStr` 缺失 5 行（均 `enabled=1`）：

- `Wake of Destruction Sentry`（`chargeboltsentry`）
- `Elemental Form`（`elementalform`）
- `StormObelisk`（`stormobelisk`）
- `stancedancertieronedefunct`
- `stancedancertiertwodefunct`

`DescStr` 缺失 11 个唯一 Key、18 行（均 `enabled=1`）：

`monclayslow`、`monregenerate`、`diablo`、`baal`、`heals Cows and Cowboys`、`monrandomaurared`、`montornadoesaoe`、`monzeal`、`mondeathstalker`、`monbonewall`、`monrathmawitheringeffigy`。

其中 `stancedancer*defunct` 从名称看是已废弃状态；`diablo`/`baal` 可能由引擎固定显示；其余建议在实际刷怪/查看怪物信息时验证。

### 3.6 词缀（`magicsuffix.txt` / `automagic.txt`）

- `magicsuffix.txt:Name`：`of Summon Aura`、`of Dummy`（均 `spawnable=1`）
- `automagic.txt:Name`：`null`、`Axe Bonus`、`Faster Cast`（共 20 行，均 `spawnable=1`；`null` 疑为占位符，`Axe Bonus`/`Faster Cast` 疑为内部工作名）

### 3.7 宠物 UI 名称（`pettype.txt`）

| 宠物类型 | 缺失 Key |
|---|---|
| `plaguevine` | `strUI13p` |
| `cyclevine` | `strUI13c` |
| `vines` | `strUI13v` |
| `walkingdecoy` | `strUI15` |
| `honor guard` | `strhgbar` |

这些是 ESR 自定义宠物/召唤物名称，若宠物头像/名称 UI 使用 `pettype.name` 会显示缺失文本。

### 3.8 套装与唯一物品（`setitems.txt` / `uniqueitems.txt`）

| 数据表 | Key | 数据行状态 |
|---|---|---|
| `setitems.txt:index` | `Tyrael's Halo_old` | `spawnable=1`，`set=Tyrael's Sanctuary_old` |
| `setitems.txt:index` | `Tyrael's Virtue_old` | `spawnable=1`，同上 |
| `setitems.txt:index` | `Tyrael's Faith_old` | `spawnable=1`，同上 |
| `uniqueitems.txt:index` | `The Perfect Cello` | `disabled=1` |
| `uniqueitems.txt:index` | `Azurewrath_old` | `disabled` 空，`spawnable` 空，`lvl=18` |

`sets.txt` 中 `Tyrael's Sanctuary_old` 的显示字段 `name` 为 `Tyrael's Sanctuary`，在 `item-names.json` 中存在（`泰瑞尔的庇护所`），因此套装名本身有文本；缺的是三个 `_old` 套装物品的 `setitems.index` Key。需确认旧套装是否仍可通过合成/掉落获得。

### 3.9 场景物件（`objects.txt`）

缺失 17 个 `Name`：`funeralpire`、`burninglogs`、`stma`、`BBQB`、`btor`、`Zoo`、`Keeper`、`ControlObject`、`DesertShrineArmor`、`DesertShrineCombat`、`DesertShrineResist`、`DesertShrineSkill`、`DesertShrineRecharge`、`DesertShrineStamina`、`PlaceUniqueChest`、`PlaceRandomTreasureChest`、`PlaceArcaneThingamajig`。

其中多项为内部占位对象；`DesertShrine*` 建议确认是否需要显示名称。

## 4. 未纳入引用的字段（避免误报）

以下字段不是本地化字符串 Key，未纳入 `data-audit.csv`：

- `cubemain.txt:description`：编辑/配方说明文本，全部 9597 个值与 strings 无对应，游戏不以此字段作为本地化 Key。
- `gems.txt:name`：英文内部名（如 `Chipped Amethyst`），游戏显示使用 `item-names.json` 的宝石 Key（如 `gcv`）。
- `difficultylevels.txt:Name`：`Normal`/`Nightmare`/`Hell` 内部难度名。
- `lvlmaze.txt:Name`、`lvlprest.txt:Name`、`objgroup.txt:GroupName`：关卡/对象组内部名。
- `hireling.txt:HireDesc`：佣兵内部描述代码（`farw`、`carw` 等），不是 strings Key。
- `sets.txt:index`：内部套装 ID；显示名称使用 `sets.txt:name`。因此 `Tyrael's Sanctuary_old` 的 `index` 缺失不构成额外文本缺失。
- 所有以 `*` 开头的注释列：`*ItemName`、`*Rune Name`、`*StringName`、`*Description` 等，游戏不把它们作为 Key 查找。
- `misc.txt:spelldesc`：数值开关，不是 Key。
- `uniqueitems.txt:*ItemName`、`setitems.txt:*ItemName`：编辑注释列，不是显示文本 Key。基础物品显示由 `misc.txt:namestr` 指向的 `item-names` 决定。

### 补充：内部名与显示名的批量差异

- `uniqueitems.txt:index` 与对应 `item-names.json` 的 `enUS` 有 164 条不同（多为拼写修正、大小写、截断名或重命名，如 `Damage Augmenter` → `Character Augmenter`）。这类差异通常是上游重命名后的内部索引保留；不建议按译文错误批量修改。
- `setitems.txt:index` 与 `enUS` 有 45 条差异，多为佣兵装备的 `-N/-NM/-H (merc only)` 后缀或拼写修正。
- `sets.txt:index` 与 `sets.txt:name`/显示名有 19 条差异，多为套装变体后缀（`-Nec`、`-Pal`、`-N` 等）。

## 5. 建议

1. **`cm7` 继续不改**：保持 `ÿc2大型神符` 与 `角色增强器`，不删除不存在的 Key 引用，也不凭推测新增文案。
2. 剩余 6 个 `official_only` 均为 `disabled=1` 的 Sunder 护符；除非上游启用这些数据行，否则不补文本。
3. 优先核对高可能可见的 `missing`：
   - `skilldesc`: `lightningstrike3`、`physicaldamagewhilewwdesc`；
   - `misc`: `me1`–`me8`、`ek2`、`dmgaugdesc`、`ascendancystonedesc`；
   - `setitems`: 三个 `_old` 套装物品（`spawnable=1`）；
   - 其余 `monstats`/`magicsuffix`/`automagic`/`pettype` 在游戏内遇到后再补。
4. 将本清单作为上游同步检查项：每次拉取上游后运行 `python tools/i18n_data_audit.py`，与当前结果（184 条：missing 178、official_only 6）对比；若上游补齐了缺失 Key，再按官方基线/术语表翻译。
5. `Ascendancy Stone` 的 `ascendancystonedesc` 若上游未提供，需由上游补充英文原文后再翻译；本分支不自行发明物品描述。
6. **2026-12-30 深入复核**：
   - 高优先级可见候选：`skilldesc` 的 `lightningstrike3`（`Lightning Strike` 短/长描述；`skills.json` 仅有 `skillname34` 闪电攻击）、`physicaldamagewhilewwdesc`（`Fire Whirlwind`/`Magic Whirlwind` 的 `desctexta3`）；`misc` 的 `me1`–`me8`（`Magic Eraser`，`spawnable=1`，`type=cube`）、`ek2`（`Elixir of Skill2`，`spawnable=1`，`type=ques`）、`dmgaugdesc`（`cm7`/`cm7n`）、`ascendancystonedesc`（`ast`，`spawnable=1`）；`setitems` 三个 `Tyrael's ..._old`（`spawnable=1`，旧套装变体）；`pettype` 5 个 UI Key；`monstats` 5 个 `NameStr` 与 11 个 `DescStr`（均 `enabled=1`）；`magicsuffix` 的 `of Summon Aura`/`of Dummy` 与 `automagic` 的 `Axe Bonus`/`Faster Cast` 需上游确认是否可见。
   - 低优先级/无需处理：`misc` 其余 35 个 `spawnable=0` Key（旧任务物品、6 件套、`md*`、`can5/6`、`rib`、`tkz` 等）；`automagic` 的 `null` 占位；`monstats` 的 `stancedancer*defunct`；`itemstatcost` 的 `ModStr3u2`/`ModStr3kSum`（未发现其他表引用）；`objects` 17 个名称多为内部占位；`The Perfect Cello`（`disabled=1`）；`Azurewrath_old`（旧版条目）；6 个 `official_only` Sunder 护符（`disabled=1`）。
   - 建议：缺失 Key 的英文与中文原文由上游补齐；本分支只做 `zhCN` 校对，不凭推测新增；每次同步后重跑 `i18n_data_audit.py`，优先核对可见候选。

## 6. 储藏箱遗留数据：`ht1` / `ht2` / `ht3`（已处理，历史记录）

`misc.txt` 第 1125–1127 行的 `ht1`（Diablo's Enhanced Horn）、`ht2`（Baal's Enhanced Eye）、`ht3`（Mephisto's Enhanced Brain）曾保留 `AdvancedStashStackable=1`、`*stash tab=materials`，但 `bankexpansionlayouthd.json`（桌面与手柄）没有对应 `AdvancedStashSlotWidget`。

核查结果：

- 3.2 v1（`5581d21e`）加入过 `ht1`/`ht2`/`ht3` 槽位；3.2 v10（`8a8d06b6`）移除槽位，同时 `um1`/`um2`/`um3` 槽位上移占位。
- 3.2.02（`306ded8c`）移除 `ht1 + ht2 + ht3 -> Hellfire Torch` 配方；3.2.11（`61f473e6`）移除 Uber Diablo/Baal/Mephisto 掉落 `ht1`/`ht2`/`ht3` 的 TC 条目。
- 当前 `cubemain.txt`、`treasureclassex.txt`、`uniqueitems.txt` 等数据表均无 `ht1`–`ht3` 引用；`spelldescstr=tristrampart` 是旧配方的过期描述。
- `upstream/main` 仍为 `AdvancedStashStackable=1`、`*stash tab=materials` 且无槽位。

处理：2026-12-28 在 `misc.txt` 与 `base/misc.txt` 中将三行的 `AdvancedStashStackable` 与 `*stash tab` 清空，避免它们被当作可存入高级储藏箱的物品；保留物品行以免旧存档引用失效。若上游确认这些物品已废弃，可进一步考虑删除数据行或清理 `spelldescstr`。
