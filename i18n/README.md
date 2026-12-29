# 简体中文（zhCN）翻译规范与官方对照

本目录服务于以下简体中文（`zhCN`）文本：

- `Eastern_Sun_Resurrected.mpq/data/local/lng/strings/*.json` 的 `zhCN` 字段；
- UI 布局文件的文本字段引用（`@Key` / `@d2r:Key`）；
- `d2rloader/plugins/esr-wiki-overlay/locales/zhCN/` 的 `ui-strings.txt`、`wiki-data.txt`、`cube-wiki-data.txt`；
- 文档站 `docs/zhCN/` 的 `.html`、`.htm`（仅简体中文文本；结构同步按 `AGENTS.md` §3.3 授权）。

约束：

- 不修改其他语言（`zhTW`、`enUS` 等）。
- 不修改 `docs/` 非简体中文内容、`LootFilters/`、布局的非文本字段或插件英文基础数据。
- 官方文本是**权威基线**：先对齐，再记录“官方待改进”项。
- 详细允许范围与合并策略见仓库根目录 `AGENTS.md`。

## 1. 官方基线

| 项 | 值 |
|---|---|
| 游戏版本 | Diablo II: Resurrected **3.4.95041**（`D2R.exe` FileVersion） |
| 来源 | `E:\SteamLibrary\steamapps\common\Diablo II Resurrected`（只读，未修改） |
| 路径 | `data/local/lng/strings` |
| 文件 | 21 个 JSON，共 12260 条 |
| 提取 | `D2RTextExtractor`（修改版）+ CascLib master（支持 Steam 3.2.1+ 新 CASC 格式） |
| 清单 | `i18n/official/3.4.95041/MANIFEST.json`（逐文件 sha256、字节数、条目数） |

基线目录是**只读快照**：

- 不直接编辑 `i18n/official/` 下的文件。
- D2R 升级后按新 build 新建目录（如 `i18n/official/3.5.xxxxx/`），保留旧目录以便追溯。
- `MANIFEST.json` 用于校验复制完整性，不作为字符串表参与对照。

## 2. 目录

```text
i18n/
├─ official/3.4.95041/   官方基线（21 个 json + MANIFEST.json）
├─ glossary.csv          术语表（游戏字符串唯一术语权威）
├─ docs-terms.csv        docs/zhCN 与 ESR Wiki 简中术语映射（多义词/旧译）
├─ overrides.csv         有意偏离官方的条目登记
├─ reports/              本地生成产物（已 gitignore，不入库）
├─ term-ignore.csv       术语校验忽略清单
├─ docs-sync-pending.md  游戏文本与 docs/ 的差异记录
├─ upstream-issues.md    数据表与字符串 Key 引用的上游遗留项
└─ README.md             本文件
tools/
├─ i18n_report.py        台账生成脚本
├─ i18n_check.py         校验脚本
├─ i18n_todo.py          分批次待改清单生成
├─ i18n_apply.py         按清单批量替换指定字段（保留编码/换行/缩进）
├─ i18n_percent_audit.py 固定值 %% 审计
├─ i18n_normalize.py     按规范规范化 zhCN（标点/空格/术语）
├─ i18n_terms.py         按 glossary 作用域校验术语
├─ i18n_review.py        生成人工审阅表
├─ i18n_data_audit.py    审计数据表引用的字符串 Key
├─ i18n_docs_check.py    docs/zhCN 结构/链接/术语只读审计
├─ i18n_wiki_check.py    ESR Wiki 简中文本只读审计
├─ i18n_audit_common.py  上述审计脚本共用辅助
└─ i18n_*.py             其余辅助脚本见文件头注释
```

`i18n/reports/` 下全部为脚本输出或一次性审阅产物（`official-vs-esr.csv`、`stats.csv`、`check-*.csv`、`term-violations.csv`、`todo-batch*.csv`、`review-*.csv`、`manual-fix-*.csv`、`*-fix.csv` 等），**不纳入版本控制**，需要时按第 7 节工作流重新生成；历史产物可从 git 历史中查看。工具链 `i18n_todo.py` 依赖 `official-vs-esr.csv`，运行前先执行 `i18n_report.py`。

## 3. 台账

生成：

```bash
python tools/i18n_report.py
```

输出 `i18n/reports/official-vs-esr.csv`，列：

`file,key,status,enUS,official_zhCN,esr_zhCN`

`status`：

| 值 | 含义 | 处理 |
|---|---|---|
| `same` | 同 Key、同 enUS、同 zhCN | 无需处理 |
| `translation_diff` | 同 Key、同 enUS、zhCN 不同 | **主要修正对象** |
| `enus_changed` | 同 Key、enUS 被 mod 改动 | 不能直接套官方文本，按术语重译并登记 overrides |
| `esr_only` | 仅 ESR 有 | 官方无基线，按术语表/参考译法处理 |
| `official_only` | 仅官方有（ESR 删除或改名） | 评审是否为有意删除 |

当前统计（21 文件，共用 Key 9379）：

```text
same            6255
translation_diff 2802
enus_changed     320
esr_only         5937
official_only    2877
```

注意：

- `official_zhCN`/`esr_zhCN` 字段可能包含换行，CSV 的物理行数大于记录数。
- 台账按 `Key` 去重。官方与 ESR 均存在少量重复 Key（`stats.csv` 的 `official_dup_keys`/`esr_dup_keys`），重复项已在统计中列出，修改前需确认游戏实际取哪一条。

## 4. 裁定规则

1. **官方优先**：Key 存在于官方且 `enUS` 相同 → 采用官方 `zhCN`。ESR 现行文本若需保留，必须在 `overrides.csv` 登记理由。
2. **enUS 被改动**：`enus_changed` 条目以官方同术语为基础重译，登记 overrides，注明原 enUS 与 ESR enUS 的差异。
3. **官方无 zhCN 或仅 ESR 有**：使用 `glossary.csv` 术语；官方缺失时可参考 d2r-reimagined 同 Key 文本（仅作风格参考，不作基线），并在 overrides 记录来源。
4. **占位符**：`zhCN` 与 `enUS` 的 `%d/%i/%s/%%` 集合必须一致；数字格式、顺序按 enUS。
5. **标点**：中文语境全部使用全角（`：`、`，`、`？`、`。`、`、`、`（）`、`……`），不使用“半角 + 空格”。
6. **空格**：数字或不译英文与中文之间加空格（`分裂成 6 道`、`每 2 秒`、`Doomhammer 想要`）；数字与 `%` 之间不加空格（`25%`）；`%` 后接中文加空格（`25% 生命`）；占位符与中文之间同样加空格（`回复 %d 生命`）。
7. **术语**：官方简中原版优先；官方没有的 ESR 新创词按统一表：Sigil 符徽、Maul 猛槌、Feral Rage 野性狂暴、Eldritch 邪术、Abyss 深渊、Miasma 瘴气、Goatman 羊头人、Primal Savagery 原始狂暴、Charm Inventory 神符物品栏、Endgame 终局、Warlock 术士、Soft Vitality/Energy 软性体能/软性能量。docs/zhCN 与 ESR Wiki 的跨语境术语见 `i18n/docs-terms.csv`。
8. **官方疑点**：官方译法可疑时先对齐（保持 `same`），在 `glossary.csv` 的 `note` 标 `official-issue`，另行评审。
9. **重复 Key**：修改前确认游戏取首条还是末条；台账以最后出现的条目为准，与 Python 字典语义一致。
10. **符文命名**：分三类。东日符文（`r01`–`r46`，图标为平假名）用假名，如 `い 符文`。原版符文（`r51`–`r83`）用“编号 + 英文 + 中文”，如 `1# El 艾尔符文`。概念符文（`r50`、`r84`–`r97`，图标为汉字）用图标单字，如 `月 符文`、`火 符文`、`空 符文`。单字后加空格，其余不加。

规范与官方不一致之处（标点为全角、数字与单位加空格）属有意偏离，已在 `overrides.csv` 中按批次登记，校验时不视为错误。

## 5. 术语表 `glossary.csv`

字段：`key,enUS,official_zhCN,esr_zhCN,match,decision,status,scope,note`

`scope` 决定校验范围，避免术语词与技能名、词缀同形时误报：

| 值 | 范围 | 例 |
|---|---|---|
| `key` | 只校验 glossary.key 指定条目 | `Block`、`strGoldLabel` |
| `stat` | 属性类条目（`ModStr`/`ItemStats`/`Moditem` 等前缀） | `Vitality`、`Mana` |
| `skill` | 仅 `skills.json` | 技能名 |
| `all` | 全库 | 无同形冲突的术语 |

校验命令：

```bash
python tools/i18n_terms.py
```

输出 `i18n/reports/term-violations.csv`。同形不同技能无法用 key 区分时，登记到 `i18n/term-ignore.csv`（`term_en,file,key,reason`）。

| 列 | 含义 |
|---|---|
| `match` | 现状：`SAME` 当前值与官方一致；`DIFF` 不一致 |
| `decision` | 取舍：`official` 采用官方；`esr` 有意保留现值；`retranslate` mod 新增/改名自译；`pending` 待决策 |
| `status` | `locked` 已定必须遵守；`provisional` 待评审 |

刷新命令（从当前字符串回填 `esr_zhCN`、`match`、`decision`）：

```bash
python tools/i18n_glossary_sync.py --apply
```

`decision` 判定规则：`SAME` → `official`；mod 新增/改名 → `retranslate`；`DIFF` 且条目级已在 `overrides.csv` 登记 → `esr`；其余 `pending`。

`overrides.csv` 与 `glossary.csv` 分工：前者是条目级证据（file + key + reason），后者是术语级决策，一个术语影响多条时只记一次。

当前 565 条：`match` 为 NEW 308、SAME 215、DIFF 42；`decision` 为 esr 297、official 237、retranslate 31；`status` 为 locked 565、provisional 0。

按 `note` 分类以 `glossary.csv` 当前内容为准，包含 ESR 新增底材、符文、技能名、UI 标签、状态名等分组。状态名以 `StrSkill*` 与 `monsters` 的短词条为来源；`Burning`、`Knockback` 等已由核心术语或词缀条目覆盖。

禁用词（除非 overrides 登记）：

- 非 Life 的“生命值”；
- 非 Mana 的“魔法值”；
- 非 Light Radius 的“光照半径”；
- 非官方概念的“攻击评级”（官方为“命中值”）。

## 6. 偏离登记 `overrides.csv`

字段：`file,key,reason,status,owner,date`

- `status`：`pending`（待批）或 `accepted`（已批准）。
- 所有与官方不一致且需要保留的 `zhCN` 都必须有行记录；校验脚本将以此判定。

## 7. 工作流

1. **更新基线**：D2R 升级 → 重新提取 → 新 build 目录 → 更新 MANIFEST。
2. **生成台账**：`python tools/i18n_report.py`。
3. **分类评审**：按 `status` 分桶；先处理 `translation_diff`。
4. **修改**：只改 `strings/*.json` 的 `zhCN`，不碰 `Key`/`id`/其他语言。
   - 批量应用官方译文：`python tools/i18n_apply.py --changes i18n/reports/todo-batch1.csv --only-apply`
   - 应用自译清单：`python tools/i18n_apply.py --changes i18n/reports/manual-fix-batch1.csv --escape-newlines`
   - 加 `--dry-run` 只统计不改文件。
5. **docs / wiki 审计（Phase 0）**：修改 `docs/zhCN/` 或插件 `locales/zhCN/` 前先运行 `python tools/i18n_docs_check.py` / `python tools/i18n_wiki_check.py`，查看 `i18n/reports/docs-check.csv`、`wiki-check.csv` 与 summary；按英文节点/上下文修正，不做全局中文词替换。
6. **校验**：`python tools/i18n_check.py`（JSON、占位符、禁用词、锁定术语、override）。
7. **游戏内抽查**：实际掉落/面板/技能说明截图确认。
8. **提交**：按文件拆分提交，术语类与内容类分开。

## 8. 修正优先级

1. `ItemStats*`、`ModStr*`、`ui.json`/`ui-controller.json` 固定文本；
2. 技能名与技能描述（`skills.json`）；
3. 物品名、词缀名（`item-names.json`、`item-nameaffixes.json`）；
4. 怪物、关卡、任务、对话、VO。

## 9. 检查与待改清单

### 检查

```bash
python tools/i18n_check.py
```

输出 `i18n/reports/check-report.csv`、`check-summary.csv`。检查项：

| code | severity | 说明 |
|---|---|---|
| `json_parse_error` | error | 文件无法解析 |
| `duplicate_key` | warning | 文件内重复 Key |
| `missing_key` | error | Key 缺失 |
| `missing_zhCN` | warning | 缺简中，回退英文 |
| `placeholder_mismatch` | error | 占位符与官方/enUS 不一致 |
| `official_placeholder_divergence` | warning | 官方 zhCN 与 enUS 占位符不同，ESR 采用 enUS 格式 |
| `official_mismatch` | warning | 与官方简中不同，待评审 |
| `banned_term` | error | 命中禁用词 |
| `color_mismatch` | error | enUS 与 zhCN 的 `ÿc` 颜色码多重集不同 |
| `glossary_lock_violation` | error | 违反锁定术语 |
| `override_target_missing` | error | override 指向不存在条目 |
| `override_unused` | warning | override 已无必要 |
| `cross_file_conflict` | warning | 同 Key 在多个文件取值不同（`chinese-overlay.json` 除外） |
| `cross_file_miss` | warning | 官方把该 Key 放在别的文件，简中与官方不同 |

当前基线结果（3.4.95041）：error 0，warning 95（`missing_zhCN` 90、`official_placeholder_divergence` 5）。

### docs / wiki 审计

```bash
python tools/i18n_docs_check.py
python tools/i18n_wiki_check.py
```

- `i18n_docs_check.py` 输出 `i18n/reports/docs-check.csv`、`docs-summary.csv`；检查缺失文件、编码、HTML 标签与块级文本结构（含块内标签签名）、本地链接/锚点与归一化引用、内联 `script`/`style` 主体、可见属性（`alt`/`title`/`placeholder`/`aria-label`）的未译/旧术语/占位符、`drop-finder.html` 的 `DF_LANG`/`DF_UI`/`DF_NAMES`、术语旧译、符文名格式、未译英文、数字与占位符差异。
- `i18n_wiki_check.py` 输出 `i18n/reports/wiki-check.csv`、`wiki-summary.csv`；检查 `wiki-data.txt`、`cube-wiki-data.txt`、`ui-strings.txt` 的编码、行/列结构、行类型计数、`\x1e`/`\x1f`、`ÿcX` 颜色码、`ENTRY` 标记、`cube-wiki-data.txt` 的 `LINE R` 配方数量与格式、术语旧译、符文名格式与未译英文；布局指令（`split`、`splitflip`、`sortable`、`socketsort`、`fiveacross`、`rowsort`、`wide`）不计入未译。
- 术语映射见 `i18n/docs-terms.csv`（`enUS,zhCN,old_zhCN,en_regex,en_exclude,status,note`）；`en_regex`/`en_exclude` 按英文上下文匹配多义词，`status` 区分 `locked` 与 `provisional`，`note` 记录游戏 Key 与依据；禁止对中文做全局替换。
- 需记录文件哈希/行数/编码基线时，加 `--write-baseline <csv>`，例如 `python tools/i18n_docs_check.py --write-baseline i18n/reports/docs-baseline.csv` 与 `python tools/i18n_wiki_check.py --write-baseline i18n/reports/wiki-baseline.csv`；基线 CSV 为生成产物，不入库。
- 已核实 `cube-wiki-data.txt` 来自插件在线配方页解析（628 条 `LINE R`），不是 `cubemain.txt` 全量（20421 条启用配方）；审计以英文基准逐行校验结构、控制符、配方数量与格式，不将 `cubemain.txt` 行数当作期望值。Phase 3 W2 补充代码级交叉核对：628 条英文/中文逐行一致，控制符、颜色码与组件数 628/628 一致；按输入材料族可自动匹配 `cubemain.txt` 407/628（Legacy Craft 36/36、Tinker 9/9、D-Stone 67/92、Sockets 25/31、Secret 67/97 等），其余 221 条为网站汇总型/带条件或替代输入的展示条目，不能按单条 `cubemain.txt` 行一一对应；未发现需改译的输入/输出代码冲突。
- 当前 Phase 4 复查基线（2026-12-29）：`i18n_check.py` 为 0 error/95 warning（`missing_zhCN` 90、`official_placeholder_divergence` 5），`i18n_terms.py` 0 违规，21 个 strings JSON 可解析，`git diff --check` 通过；docs 为 0 error、17 warning（仅剩既有上游链接缺口：`anointments.htm`/`changelogs.html`/`corruptions.htm` 各 1 条 `../styles.css` 缺失、`unique_weapons.htm` 14 条上游锚点缺失；`gemwords.htm` 原 3419 条 `old_term`/`number_mismatch` 已修复；结构/内联脚本/引用漂移 error 0）；wiki 为 0 error、0 warning（`wiki-data.txt`、`cube-wiki-data.txt`、`ui-strings.txt` 均 0 error/0 warning）。`wiki-data.txt` 共 112,923 行、17 页；15 个由网站页面重建的页面按 `locale_align` 节点对齐规则使用 `docs/zhCN` 生成，welcome 手工校正，ias-calculator 通过 `ui-strings.txt` 与页面内文本校正；17 个 PAGE 不变，ENTRY 150、BLOCK 4627 与当前持平，颜色码 112,057 个、`\x1e` 6,446 个、`\x1f` 146,940 个与英文基准一致；`cube-wiki-data.txt` 981 行、`ui-strings.txt` 329 行。`wiki-data.txt` 的 `BLOCK` 字段 6 类型标签已恢复简体中文（国家名保留英文键由 `ui-strings.txt` 本地化）。剩余项（上游链接缺口、历史底材用词）与离线游戏验证提示记录在 `i18n/docs-sync-pending.md`。审计脚本默认不因 error 返回非零；`--strict` 可用于 CI 式检查。

### 数据表引用审计

```bash
python tools/i18n_data_audit.py
```

输出 `i18n/reports/data-audit.csv`，检查 `data/global/excel/*.txt` 的显示文本字段是否在 ESR strings 中存在对应 Key，区分 `missing`（ESR 与官方均无）与 `official_only`（官方有、ESR 无）。结果与已知上游遗留项记录在 `i18n/upstream-issues.md`。

### 待改清单

```bash
python tools/i18n_todo.py
```

只收录 `translation_diff`，按优先级分四批：

| 批次 | 文件 | 条数 |
|---|---|---|
| `batch1` | `item-modifiers.json`、`ui.json`、`ui-controller.json` | 257 |
| `batch2` | `skills.json` | 335 |
| `batch3` | `item-names.json`、`item-nameaffixes.json` | 1351 |
| `batch4` | 其余文件 | 859 |

`action` 列：`apply_official`（可直接采用官方简中）/ `retranslate`（官方缺 `zhCN`，需自译）。

### 已应用：batch1

| 项 | 结果 |
|---|---|
| `apply_official` | 254 条（`item-modifiers` 146、`ui` 93、`ui-controller` 15） |
| 自译清单 `manual-fix-batch1.csv` | 34 条（`item-modifiers` 33、`skills` 1） |
| `same` | 6255 → 6509（+254） |
| `translation_diff` | 2802 → 2548（−254） |
| `banned_term` | 7 → 0 |
| `placeholder_mismatch` | 30 → 0 |
| `error` 总数 | 37 → 0 |

`batch1` 剩余 3 条 `retranslate` 均为官方缺 `zhCN`，现有中文可用：`ChroniclePropertyGroupListBullet`（`• `）、`StrSklTree2`（`选择`）、`StrSklTree28`（`变换`）。

`overrides.csv` 已登记 3 条 `enus_changed`：`ModStr2h`、`ModStr4c`、`ItemStatsrejuv2`。

### 已应用：batch2

| 项 | 结果 |
|---|---|
| `apply_official` | 299 条（`skills.json`） |
| 自译 `manual-fix-batch2.csv` | 30 条（28 `keep`、2 `revise`），6 条空值跳过 |
| `same` | 6509 → 6808（+299） |
| `translation_diff` | 2548 → 2249（−299） |

2 条 `revise`：`StrSkillFasterHitRecovery` → `+%d 更快速打击回复`；`SynMoveSpeedPerLevel` → `%s：每级 %+d%% 跑步/步行速度`。

30 条自译已在 `overrides.csv` 登记（官方缺 `zhCN`，保留自译）。`tools/i18n_todo.py` 现跳过 override 条目与空值条目；`override_unused` 仅在官方有 `zhCN` 时判定。

### 已应用：batch3

| 项 | 结果 |
|---|---|
| `apply_official` | 1351 条（`item-names.json` 842、`item-nameaffixes.json` 509） |
| `same` | 6808 → 8159（+1351） |
| `translation_diff` | 2249 → 898（−1351） |

### 已应用：batch4（官方部分）

| 项 | 结果 |
|---|---|
| `apply_official` | 773 条（`bnet` 5、`chinese-overlay` 8、`commands` 11、`item-gems` 23、`levels` 242、`monsters` 388、`objects` 18、`quests` 6、`shrines` 26、`vo` 46） |
| 自译待确认 | 86 条（`vo.json`），审查表 `manual-fix-batch4-review.csv` |

自译审查：24 条建议统一官方专名/术语，2 条需人工决定，60 条保留。待确认后生成 `manual-fix-batch4.csv` 并应用。

当前总计：`same` 8932、`translation_diff` 125、`enus_changed` 320、`esr_only` 5937、`official_only` 2877；`error` 0、`warning` 217。

注意：`suit` 的官方简中为“束衣”，应用后截图中的“野兽衣装”会变为“野兽束衣”。如要保留“衣装”，需在 `overrides.csv` 登记。

### 已处理：enus_changed 320 条

`enUS` 被 mod 改写的条目，按“语义重译 + 官方术语”处理：

| 类别 | 条数 | 处理 |
|---|---|---|
| `placeholder_only` | 17 | 采用官方句式，`%d`→`%+d` |
| `minor` | 57 | 55 条套官方简中，2 条保留（`Charmdes`、`ItemStatsrejuv2`） |
| `major` | 245 | 全部按官方术语重译或保留，登记 override |
| 无官方 `zhCN` | 1 | `StrSkillAffixes` 保留现有译文 |

主要术语修正：

| 原 | 改 | 依据 |
|---|---|---|
| 刨肉沉沦魔 / 暗黑沉沦魔 / 魔妖沉沦魔 | 利刃魔 / 暗魔 / 小恶魔 | 官方 `Carver`、`DarkOne`、`Devilkin` |
| 剥皮手 / 冥河鬼娃 / 扭曲沉沦魔 / 不死怪物 | 剥离者 / 冥河娃娃 / 扭曲魔 / 亡灵 | 官方 `Flayer`、`StygianDoll`、`WarpedFallen` |
| 圣坛 | 魔坛 | 官方 `Shrine` |
| 灵气 | 光环 | 官方 `skillsd98` |
| 魔像 | 傀儡 | 官方 `FireGolem` 等 |
| 集气 | 充能 | 官方 `skillname24` |
| 雷电 / 冰冷 | 闪电 / 冰霜 | 官方 `ModStr1k`、`ModStr1j` |
| 机率 / 准确率 | 几率 / 命中值 | 官方 `StrSkill10` |
| 日文音节机翻（我、你好、妈等） | 音译（伊、约、真等） | `item-runes` 66 条，按五十音音译 |

`ui-controller` 的 `UseTokenOfAbsolutionController` 保留 `\uE013` 手柄图标转义，勿写成普通空格。

### 已处理：固定值 %%

20 个条目、39 处 `%%` 改为单 `%`（`enUS` 与 `zhCN` 同步）：

| 组 | 条目 | 说明 |
|---|---|---|
| 地图描述 | 16 | `普通精英怪群数量增加 100%%` 等 |
| `leddesc` | 1 | 4 处 `+1%%` 与 `50%% 效率` |
| `permafroststorm2` | 1 | `100%% 物理伤害转化为寒冷伤害` |
| 药水 | 2 | `ItemStatsrejuv1new`、`ItemStatsrejuv2` |

判定规则：含 `%d`/`%s` 等占位符的格式化文本保留 `%%`；不含占位符的固定值文本直接写 `%`。

`python tools/i18n_percent_audit.py` 复检结果为 0 条目。

### 已处理：N1–N4 规范化

```bash
python tools/i18n_normalize.py --rule punctuation --apply
python tools/i18n_normalize.py --rule spacing --apply
python tools/i18n_normalize.py --rule terms --apply
python tools/i18n_normalize.py --rule terms4 --apply
```

| 批次 | 内容 | 变更条目 |
|---|---|---|
| N1 | 标点全角：`：` `，` `？` `。` `（）` `……` | 721 |
| N2 | 数字/英文/占位符与中文之间加空格 | 698 |
| N3 | 术语批量：机率、生命值、冰冷、集气、魔像、雷电、灵气、圣坛、准确率、魔法值、著 | 307 |
| N4 | 新创词：符徽、猛槌、野性狂暴、怪异法珠、软性体能、生命最大值 | 11 |

排除项：

- 颜色码 `ÿcX`、URL、D2 标记 `<...>`、`%0`/`%1` 位置引用、`R.I.P.`、小数
- `keybinds.json` 整文件跳过
- 官方固定说法保留：`冰冷之原`、`冰冷乌鸦`、`冰冷时间`、`显著`
- 含 `%0`/`%1` 的格式串跳过标点处理，仅补空格

四条规则复查均为 0 变更，可重复执行。

### 重复 Key 解析规则

实验（离线，`Skillname224` 德鲁伊“狼人变化”）：

| 数组顺序 | 显示 |
|---|---|
| 首条 A、末尾 B | A |
| 首条 B、末尾 A | B |

结论：**D2R 取数组首条，与 `id` 大小无关**。同一 Key 多次出现时，只有最先出现的条目生效。

据此删除 `commands.json` 的 `D2CommandFriendsRevokeDescription` id 25183，保留首条 id 25123：

```bash
python tools/i18n_dedup.py --file commands.json --drop-id 25183 --apply
```

`i18n_check.py` 的 `duplicate_key` 已归零。

## 10. 待办

### 已完成

| 项 | 结果 |
|---|---|
| 官方基线冻结 | 21 文件、12260 条，`i18n/official/3.4.95041` |
| batch1–4 官方对齐 | 2777 条，四批归零 |
| `enus_changed` 320 条 | 按官方术语重译，全部登记 override |
| 固定值 `%%` | 20 条目、39 处改单 `%`，审计为 0 |
| N1–N4 规范化 | 标点 721、空格 698、术语 307、新创词 11，规则幂等 |
| 重复 Key | 内容相同 3 组、内容不同 1 组，按首条优先清理 |
| `glossary.csv` | 565 条（locked 565、provisional 0），覆盖技能、UI、状态名、底材、符文、职业名、进阶职业名、技能分页与文档确认术语，含 `decision` 列 |
| `official_only` 2877 | 全部为 mod 内容调整（改名 1197、删除 1680），不恢复 |
| `esr_only` 5937 | 全部为 mod 新增，翻译由批次流程覆盖 |
| 缺译核查 | `enUS` 非空而 `zhCN` 空：0 条 |
| P1 明确错误 | 53 条：符文名 43、繁体 7、引号/误译/英文残留 3 |
| P2 格式统一 | 184 条：`+%d`→`%+d`、`：` 后去空格；校验将 `%+d` 视同 `%d` |
| P3 行尾空格 | 73 条，保留列表前缀 `• ` 与空值占位 |
| P4 抽样 | 20 条：OK 8、MINOR 7、ISSUE 4、NOTE 1，见 `p4-sample-review.csv` |
| 颜色码修复 | 36 条：符文前缀 20、PUA 转 ÿc 8、错位条目 8 |
| 错位重译 | 13 条：`圣化（饰品）` 6、`巫妖王加成` 6、`eternalreigndesc` 1 |
| 外部引用 | 79 条：`s01`–`s30` 输出符文名 77、底材英文 2 |
| 术语校验 | 按 scope 校验后 0 违规；技能名引用统一 11 条 |
| 审阅表 | 6899 行：`review-item-modifiers` 1504、`review-skills` 1767、`review-item-names` 3628 |
| 宝石品级 | Flawless 头骨与水晶前缀统一 23 条；Blemished 改「莹润的」；宝石旧称 21 条 |
| 插件文本 | `material-upgrade` 480 条写入 `item-modifiers`，键位提示规范 3 条 |
| 符文命名 | 东日 46 条改假名、原版 33 条加编号与英文；选择器与配方引用 82 条同步 |
| 概念符文 | 15 条改为图标单字加空格，简体风/龙 |
| UI 布局与插件文本 | `ui.json` 新增 8 条（储物箱标签/搜索/转移/魔盒配方）；4 个布局文本字段改 `@Key`；`esr-wiki-overlay` 插件文本 3 条统一为“赫拉迪姆魔盒”，布局覆盖 `HoradricCubeButtonhd.json` |
| Phase 0 docs/wiki 审计 | `i18n/docs-terms.csv`、`i18n_docs_check.py`、`i18n_wiki_check.py`、`i18n_audit_common.py`；docs 7 error / wiki 0 error 基线；补漏修正术语表列错位、布局指令白名单、配方/行类型计数、数字与引用及内联资源审计、基线输出；`AGENTS.md` §3.3 结构同步条款 |
| Phase 1 docs 结构同步 | 修复 `specializations.htm`、`unique_armors.htm`、`unique_weapons.htm`、`runewords.htm`、`sets.htm` 标签/块结构差异，新增并补译 `changelogs.html`；docs 审计 error 7→0，warning 12768→15336（原跳过审计的文件恢复逐块检查） |
| Phase 2 D1 | 修正 `Eastern Sun Resurrected Cube Recipes.html`、`gems.htm`、`unique_armors.htm`、`unique_weapons.htm`、`runewords.htm`、`sets.htm` 的术语、符文名与数字翻译；docs 审计 warning 15336→9432，D1 六页除 `unique_weapons.htm` 上游缺锚点 14 条外 0 警告 |
| Phase 2 D2 | 修正 `weapons.htm`、`armors.htm`、`prefixes.htm`、`suffixes.htm`、`quality_affixes.htm`、`unique_mythicals.htm`、`unique_others.htm`、`special_crafting_outcomes.htm`、`corruptions.htm`、`anointments.htm`、`vessel_of_souls.htm` 的术语、底材名、数字与未译文本；同步 `sets.htm`、`unique_armors.htm`、`unique_weapons.htm`、`unique_mythicals.htm` 的底材链接文本；docs 审计 warning 9432→3805，D2 十一页仅 `corruptions.htm`、`anointments.htm` 各 1 条 `../styles.css` 上游缺失警告 |
| Phase 2 D3 | 修正 `index.html`、`installation_guide.html`、`ias-calculator.html`（标签与插件 `ui-strings.txt` 对齐，Faster Cast Rate 保留锁定术语“更快速施法”）、`skill_information.htm`、`weapon_mastery.html`、`kill_ledger.htm`、`endgame_maps.htm`、`Eastern Sun Resurrected Maps.html`、`ascendancies.htm`、`specializations.htm`、`drop-finder.html` 的术语、漏译、数字、标点与空格；`drop-finder.html` 的 `DF_UI` 与 `DF_NAMES` 物品名按游戏 strings 同步；`docs-terms.csv` 的 Chipped 旧译正则排除 `碎宝石`（Crushed Gem）误报；docs 审计 warning 3805→3419，D3 十一页 0 warning |
| Phase 3 W1 | 修正 `d2rloader/plugins/esr-wiki-overlay/locales/zhCN/ui-strings.txt`（329 行）的术语与样式：优惠券→兑换券、护身符→护符、God/Heaven/Null Rune 统一为“神 符文/天 符文/空 符文”、6 处合成→重塑/放入魔盒、Faster Cast Rate→更快速施法、Exceptional→优异、Superior→精良、Blemished ingredients→莹润的材料、Knuckle→指拳、Act→幕、Hands→持握，对齐 `docs/zhCN/ias-calculator.html` 文案；wiki 审计 warning 16681→16676，`ui-strings.txt` 0 warning |
| Phase 3 W2 | 修正 `d2rloader/plugins/esr-wiki-overlay/locales/zhCN/cube-wiki-data.txt`（981 行、628 条 `LINE R`）：优惠券、十字弓、方块、护身符等旧译与符文名/未译英文、套装底材转换名称、贴纸/随机牌/钵金/堕落/机率统一；保留锁定术语“城镇传送卷轴”（6 处均对应 cubemain `tsc`）与“合成”（Craft 语境）；628 条控制符、颜色码与组件数不变；wiki 审计 warning 16676→16168，`cube-wiki-data.txt` 0 error/0 warning；`cubemain.txt` 输入材料族匹配 407/628，其余为网站汇总型条目 |
| Phase 3 W3 | 重建 `d2rloader/plugins/esr-wiki-overlay/locales/zhCN/wiki-data.txt`（112,923 行、17 页）：15 个网站页面按 `locale_align` 节点对齐规则使用 `docs/zhCN` 生成，welcome 手工校正，ias-calculator 通过 `ui-strings.txt` 与页面文本校正；旧译、符文名、未译英文与混合英文清理，17 个 PAGE 不变，ENTRY/BLOCK 计数持平，颜色码与控制符计数不变；wiki 审计 warning 16168→0，三文件 0 error/0 warning |
| Phase 4 收尾 | 完成基线校验与 docs/wiki 审计（`i18n_check.py` 0 error/95 warning、`i18n_terms.py` 0 违规、21 个 JSON 可解析、`git diff --check` 通过、wiki 0 error/0 warning）；确认 docs 结构/内联脚本/引用漂移 error 0，插件 `wiki-data.txt` 112,923 行/17 页、`cube-wiki-data.txt` 981 行/628 条 `LINE R`、`ui-strings.txt` 329 行，行类型/控制符/颜色码与英文基准一致；更新 `i18n/docs-sync-pending.md` 标记 W1/W2/W3 与 D1/D2/D3 完成项，登记当时 `gemwords.htm` 3419 条剩余 warning、上游链接缺口与历史底材用词待确认项，并记录重启游戏离线验证要求 |
| Phase 4 复查 | 修复 W3 重建导致 `wiki-data.txt` 的 `BLOCK` 字段 6（类型筛选标签）回退为英文的问题：除国家名保留英文键由 `ui-strings.txt` 本地化外，类型标签恢复简中；同步重建 `gemwords` 页。修复 `docs/zhCN/gemwords.htm` 3419 条 `old_term`/`number_mismatch`；docs 审计 0 error/3419→17 warning（仅余上游链接缺口），wiki 0 error/0 warning；`gemwords.htm` 仅变更文本节点，标签/属性/脚本/链接未变 |
| Phase 4 复查（职业名与标点） | 按官方 `i18n/official/3.4.95041/` 校正职业名 `Sorceress`→`巫师`、`Assassin`→`猎法者`（覆盖 `docs/zhCN`、插件三文件及 ESR 专属 `item-modifiers`/`skills` 字符串；保留官方/现行物品名）；将插件中文文本 ASCII `:;(),?` 统一为全角 `：；，（）？`，保留颜色码、控制符、URL、小数与列表编号；清理可见旧底材称（`斗蓬`→`披风`、`灵魂之冠`→`灵魂王冠`、`黄铜拳套`→`黄铜指拳` 等）；docs 审计仍 0 error/17 warning，wiki 0 error/0 warning，`wiki-data.txt` 112,923 行/17 页、`cube-wiki-data.txt` 981 行/628 条 `LINE R` 结构不变 |
| Phase 4 复查（术语表与官方复核） | 15 个进阶职业名与 15 个升华石物品名统一词根（剑术大师/血魔法师/铁矢/破命者/法力守望者/灵魂守望者/造世者/觉醒者/游牧民等）；`Super Unique` 确认官方 3.4.95041 无对应条目、ESR 无对应 Key，统一 `超级精英`；`Act 1–5` 确认官方用“幕”（`第一幕`/`一幕`），docs/zhCN 与插件统一为 `第一幕–第五幕`（中文数字）；符文名按 `item-runes.json` 与 glossary 核对，docs/zhCN 与插件无旧符文名残留；清理 `item-modifiers`/docs/插件中残留职业称谓“女巫”（保留专名“女巫猎人/女巫之眼/怪物名”）；docs-terms 20 项 provisional 锁定，glossary 扩充至 521 条（locked 470、provisional 51）；docs 审计 0 error/17 warning，wiki 0 error/0 warning |

| Phase 4 复查（51 项 provisional 锁定） | `glossary.csv` 的 51 条 `provisional` 全部锁定（locked 521、provisional 0）；`ModStr3m` 按 accepted override 改为“撕裂伤口”，`ModStr1k` 统一为“冰霜抗性”并同步 `docs/zhCN` 与插件，`Skillname243` 清理为 `Primal Savagery`，`Skillname377`/`Skillname386` 因官方无对应统一为“神性”“古神风暴”；`i18n_check.py` 锁定术语改为比较 `esr_zhCN`，`i18n_terms.py` 跳过 `retranslate` 条目 |
| Phase 4 复查（术语补全与残留统一） | `glossary.csv` 增至 555 条（locked 555、provisional 0），`docs-terms.csv` 增至 91 条；修复 `wiki-data.txt` 61 条神话底材副标题 `普通 mXX`→`神话 mXX`；词缀/装备描述统一 `+X XXX技能`（后续按官方 `item-modifiers.json` 复核改回 `+X XXX技能等级`，见下一行）；`docs/zhCN` 与插件统一 `神秘的奶牛关`、`冰霜`系术语、技能分页与精通名称；`skills.json`/`item-modifiers.json` 同步残留 `冷霜箭`/`冰寒`；docs 审计 0 error/17 warning，wiki 0 error/0 warning，结构/控制符/颜色码不变 |
| Phase 4 复查（词缀名与技能等级） | 按官方 `item-nameaffixes.json` 为主、ESR 同名条目为辅统一 `docs/zhCN/prefixes.htm`/`suffixes.htm` 的前缀/后缀名称（214/139 个唯一名、5,091/5,218 行），同步 `item-nameaffixes.json` 21 条与 `wiki-data.txt` 的 `item-affixes` 页 9,424 行；`docs/zhCN`/插件所有职业专属技能描述按官方 `item-modifiers.json` 统一回 `+X XXX技能等级`，ESR `ModStrge9` 修正并登记 override；`docs-terms.csv` 增加 `Emerald` 词缀例外；docs 审计 0 error/17 warning，wiki 0 error/0 warning，结构/控制符/颜色码不变 |
| Phase 4 复查（技能分页方案 B 与 To 残留） | 按方案 B 将 24 个 `StrSklTabItem*` 技能树页签统一为官方 `SkillCategory*` 名称（`标枪和长矛`/`被动和魔法`/`弓和十字弩`/`战斗精通`/`召唤`/`变形`/`元素`/`恶魔`/`邪术`/`混沌` 等），同步 `item-modifiers.json`、`glossary.csv` 与 `overrides.csv`；`ItemModifierClassSkill`/`ItemModifierNonClassSkill` 恢复官方 `%+d 至%s`/`%+d 至%s %s` 空格；`docs/zhCN` 与插件修复 `召唤术`、`钢铁傀儡`、`To/to`→`至`、`Random ... Skill` 中文化及技能分页旧称；docs 审计 0 error/17 warning，wiki 0 error/0 warning，结构/控制符/颜色码不变 |

### 剩余

- 本轮补充：`glossary.csv` 增至 565 条（新增符文家族、奶牛关、技能分页、精通/冰霜系与常见物品术语，并补齐 24 个技能分页条目）；`docs-terms.csv` 维持 91 条并更新技能分页目标；同步修正 `wiki-data.txt` 神话底材副标题、词缀/装备描述技能措辞、`docs/zhCN` 与插件的奶牛关名称及残留冰霜/技能分页术语；进一步统一词缀前缀/后缀名称、`+X XXX技能等级` 技能描述与技能分页方案 B（详见 `i18n/docs-sync-pending.md`）。
- 可选：`glossary.csv` 继续扩充怪物名、关卡名、词缀名。
- 可选：`official_only` 的 1197 条改名条目做人工抽查，确认译文随新 Key 迁移。
- 可选：`D2CommandFriendsRevokeDescription` 已在单机确认取首条，如需可在战网聊天再复核。
- P4 全量语义审阅（约 1700 条长描述），当前仅抽样。
- 外部引用扫描已覆盖 `s01`–`s96`；`item-names` 中仍有底材英文（如 `NM`、`II`、`TP`）属缩写，保留。
- 审阅表 6899 行待人工过一遍，优先看 `latin`、`num`、`banned` 标记。
- 既有上游链接缺口、`平衡斧` 4 处旧赌博提示等待确认项见 `i18n/docs-sync-pending.md`；离线游戏验证已验证过 `welcome`、`runes`、`cube`、`uniques` 页面，职业名、全角标点、词缀名称、技能分页与术士 `技能等级` 提示改动后需重启游戏复核。
